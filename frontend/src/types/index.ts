export interface Document {
    id: string;
    filename: string;
    file_size: number;
    mime_type: string;
    status: 'uploaded' | 'processing' | 'completed' | 'failed';
    page_count: number;
    processing_time?: number;
    confidence_avg?: number;
    needs_review: boolean;
    storage_path_redacted?: string;
    created_at: string;
    updated_at: string;
    task_id?: string;
}

export interface PHIDetection {
    id: string;
    document_id: string;
    entity_type: string;
    start_position: number;
    end_position: number;
    confidence: number;
    original_text: string;
    reviewed: boolean;
    corrected_text?: string;
    reviewed_by?: string;
    reviewed_at?: string;
}

export interface DocumentStatus {
    status: string;
    progress: number;
    message?: string;
    confidence_avg?: number;
    needs_review?: boolean;
}
