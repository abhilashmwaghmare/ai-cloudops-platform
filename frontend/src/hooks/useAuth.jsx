import { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem('cloudops_user');
    return raw ? JSON.parse(raw) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('cloudops_token'));
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (token && !user) {
      api
        .get('/auth/me')
        .then((res) => {
          setUser(res.data);
          localStorage.setItem('cloudops_user', JSON.stringify(res.data));
        })
        .catch(() => {
          setToken(null);
          setUser(null);
          localStorage.removeItem('cloudops_token');
          localStorage.removeItem('cloudops_user');
        });
    }
  }, [token, user]);

  const login = async (email, password) => {
    setLoading(true);
    try {
      const res = await api.post('/auth/login', { email, password });
      setToken(res.data.access_token);
      setUser(res.data.user);
      localStorage.setItem('cloudops_token', res.data.access_token);
      localStorage.setItem('cloudops_user', JSON.stringify(res.data.user));
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const register = async (full_name, email, password, role = 'viewer') => {
    setLoading(true);
    try {
      const res = await api.post('/auth/register', { full_name, email, password, role });
      setToken(res.data.access_token);
      setUser(res.data.user);
      localStorage.setItem('cloudops_token', res.data.access_token);
      localStorage.setItem('cloudops_user', JSON.stringify(res.data.user));
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const logout = async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // Ignore network errors on logout
    }
    setToken(null);
    setUser(null);
    localStorage.removeItem('cloudops_token');
    localStorage.removeItem('cloudops_user');
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, setUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
