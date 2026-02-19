import React, { createContext, useContext, useState, useEffect } from 'react';
import { apiClient } from '../api/client';
import { useAuth } from './AuthContext';

interface Tenant {
    id: string;
    hospital_name: string;
    logo_url?: string;
}

interface TenantContextType {
    tenant: Tenant | null;
    isLoading: boolean;
    refreshTenant: () => Promise<void>;
}

const TenantContext = createContext<TenantContextType | undefined>(undefined);

export const TenantProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const { isAuthenticated } = useAuth();
    const [tenant, setTenant] = useState<Tenant | null>(null);
    const [isLoading, setIsLoading] = useState(false);

    const fetchTenant = async () => {
        if (!isAuthenticated) return;

        try {
            setIsLoading(true);
            const response = await apiClient.get('/tenants/me');
            setTenant(response.data);
        } catch (error) {
            console.error('Failed to fetch tenant:', error);
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        if (isAuthenticated) {
            fetchTenant();
        }
    }, [isAuthenticated]);

    return (
        <TenantContext.Provider value={{ tenant, isLoading, refreshTenant: fetchTenant }}>
            {children}
        </TenantContext.Provider>
    );
};

export const useTenant = () => {
    const context = useContext(TenantContext);
    if (context === undefined) {
        throw new Error('useTenant must be used within a TenantProvider');
    }
    return context;
};
