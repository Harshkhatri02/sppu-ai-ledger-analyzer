const API_URL = 'http://localhost:8000/api';

export const checkHealth = async () => {
    try {
        const res = await fetch(`${API_URL}/health`);
        return await res.json();
    } catch {
        return null;
    }
};

export const fetchData = async () => {
    try {
        const res = await fetch(`${API_URL}/data`);
        const data = await res.json();
        if (data.status === 'error') return null;
        return data;
    } catch {
        return null;
    }
};

export const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData,
    });
    return await res.json();
};

export const fetchExcelData = async () => {
    try {
        const res = await fetch(`${API_URL}/export-excel`);
        const data = await res.json();
        if (data.status === 'error') return null;
        return data;
    } catch {
        return null;
    }
};
