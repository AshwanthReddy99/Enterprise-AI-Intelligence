import axios from 'axios';
const api = axios.create({baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000', timeout: 180000});
api.interceptors.request.use(config => { const token=sessionStorage.getItem('token'); if(token) config.headers.Authorization=`Bearer ${token}`; return config; });
api.interceptors.response.use(r=>r, e=>{if(e.response?.status===401 && !e.config?.url?.startsWith('/auth/login')) {sessionStorage.removeItem('token'); window.dispatchEvent(new Event('auth-expired'));} return Promise.reject(e);});
export const errorText=e=>{const d=e.response?.data?.detail;return typeof d==='string'?d:Array.isArray(d)?d.map(x=>x.msg).join('; '):e.message||'Request failed';};
export default api;
