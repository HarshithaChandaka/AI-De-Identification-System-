import asyncio
import os
from typing import List
from uuid import UUID
from datetime import datetime

from celery import Task
from celery.utils.log import get_task_logger
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from app.core.config import settings
from app.worker.celery_app import celery_app
# from app.database import SessionLocal # Removed to avoid global loop binding
from app import crud, models, schemas
from app.core.storage import storage
from app.core.ocr import ocr_processor
from app.core.redactor import redactor
from app.models.document import Document
from app.models.phi_detection import PHIDetection
from app.models.audit_log import AuditLog

logger = get_task_logger(__name__)
logger.info("=== WORKER MODULE RELOADED WITH NEW CONCURRENCY & REDACTION RULES ===")

async def _process_document_async(document_id: UUID, tenant_id: UUID, user_id: UUID, task: Task):
    # Create a dedicated engine for this task to avoid Event Loop issues with global engines
    engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    try:
        async with async_session() as db:
            document = None
            try:
                # 1. Fetch Document
                document = await crud.document.get(db, id=document_id, tenant_id=tenant_id)
                if not document:
                    logger.error(f"Document {document_id} not found")
                    return

                # Update status to processing
                document.status = "processing"
                document.processing_time = 0 # Start timer logic in real app
                # db.add(document) # crud update helper might be better
                await db.commit()

                # 2. Download from MinIO
                logger.info(f"Downloading file {document.storage_path_raw}")
                file_bytes = storage.download_file(document.storage_path_raw)
                
                # 3. OCR / Text Extraction
                task.update_state(state='PROGRESS', meta={'current': 20, 'total': 100, 'status': 'Extracting Text'})
                logger.info("Extracting text and layout...")
                
                # Detect mime type logic wrapper
                mime_type = document.mime_type or "application/octet-stream"
                
                # Use new OCR method
                pages_data = ocr_processor.extract_text_with_positions(file_bytes, mime_type)
                
                original_text = ""
                page_count = len(pages_data)
                
                if page_count == 0 and mime_type == "text/plain":
                     # Fallback for plain text
                     original_text = file_bytes.decode('utf-8', errors='ignore')
                     page_count = 1
                else:
                     # Reconstruct full text from pages for storage/indexing
                     for p in pages_data:
                         page_text = " ".join([w['text'] for w in p['words']])
                         original_text += f"\n--- Page {p['page_number']} ---\n{page_text}"

                # DEBUG LOG: Show what the OCR actually saw
                logger.info(f"--- EXTRACTED TEXT (First 500 chars) ---\n{original_text[:500]}\n----------------------------------------")

                document.page_count = page_count
                await db.commit()

                # 4. Detect PHI (lazy import)
                task.update_state(state='PROGRESS', meta={'current': 40, 'total': 100, 'status': 'Detecting PHI'})
                logger.info("Detecting PHI...")
                from app.core.detector import detector
                
                # Run detection on full text for DB records
                analyzer_results = detector.detect_phi(original_text)
                
                # 5. Save Detections
                confidence_sum = 0.0
                phi_detections = []
                
                for res in analyzer_results:
                    detected_text = original_text[res.start:res.end]
                    logger.info(f"!!! DETECTED PHI: {res.entity_type} -> '{detected_text}' (Score: {res.score})")
                    
                    confidence_sum += res.score
                    detection = PHIDetection(
                        document_id=document_id,
                        tenant_id=tenant_id,
                        entity_type=res.entity_type,
                        start_position=res.start, # Note: this is on full text
                        end_position=res.end,
                        confidence=res.score,
                        original_text=original_text[res.start:res.end],
                        reviewed=False
                    )
                    db.add(detection)
                    phi_detections.append(detection)
                
                avg_confidence = (confidence_sum / len(analyzer_results)) if analyzer_results else 1.0
                
                # 6. Redact
                task.update_state(state='PROGRESS', meta={'current': 70, 'total': 100, 'status': 'Redacting'})
                logger.info("Redacting...")
                
                if mime_type == "application/pdf" or mime_type.startswith("image/"):
                    # PDF/Image Redaction Pipeline
                    # We treat images as 1-page PDFs for redaction output
                    # match logic happens inside redact_pdf using the detector per page
                    redacted_bytes = redactor.redact_pdf(pages_data, detector.detect_phi)
                    
                    # Force output to be PDF for consistency and browser viewing
                    # FIX: Use document ID to avoid filename collisions overwriting past reports!
                    redacted_filename = f"{document_id}_redacted_{document.filename}.pdf" 
                    redacted_path = f"{tenant_id}/redacted/{redacted_filename}"
                    content_type = "application/pdf"
                    
                    # Upload bytes
                    storage.upload_file(redacted_bytes, redacted_path, content_type)
                else:
                    # Fallback Text Redaction
                    redacted_text = redactor.redact_text(original_text, analyzer_results)
                    # FIX: Use document ID to avoid filename collisions
                    redacted_filename = f"{document_id}_redacted_{document.filename}.txt"
                    redacted_path = f"{tenant_id}/redacted/{redacted_filename}"
                    content_type = "text/plain"
                    storage.upload_file(redacted_text.encode('utf-8'), redacted_path, content_type)

                # 8. Update Document Status
                task.update_state(state='PROGRESS', meta={'current': 90, 'total': 100, 'status': 'Finalizing'})
                document.status = "completed"
                document.storage_path_redacted = redacted_path
                document.confidence_avg = avg_confidence
                document.needs_review = avg_confidence < 0.7
                
                # 9. Create Audit Log
                audit_log = AuditLog(
                    action="DOCUMENT_PROCESSED",
                    user_id=user_id,
                    document_id=document_id,
                    tenant_id=tenant_id,
                    phi_summary={"count": len(analyzer_results)},
                    confidence_scores={"average": avg_confidence},
                    # system_version="1.0"
                )
                db.add(audit_log)
                
                await db.commit()
                logger.info(f"Document {document_id} processed successfully")

            except Exception as e:
                logger.error(f"Error processing document {document_id}: {str(e)}")
                # Handle failure status
                if document:
                    document.status = "failed"
                    await db.commit()
                raise e
    finally:
        await engine.dispose()

@celery_app.task(bind=True, max_retries=3)
def process_document(self, document_id: str, tenant_id: str, user_id: str):
    async def _run():
        await _process_document_async(UUID(document_id), UUID(tenant_id), UUID(user_id), self)

    try:
        asyncio.run(_run())
    except Exception as exc:
        logger.error(f"Task failed: {exc}")
        self.retry(exc=exc, countdown=60)
