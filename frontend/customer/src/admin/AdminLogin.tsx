import React, { useState } from 'react';
import { Lock, UtensilsCrossed, Loader2 } from 'lucide-react';
import { adminLogin } from '../services/api';
import { useToast } from '../context/ToastContext';

interface AdminLoginProps {
  onLoginSuccess: (username: string) => void;
}

export const AdminLogin: React.FC<AdminLoginProps> = ({ onLoginSuccess }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const toast = useToast();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!username.trim() || !password) {
      toast.warning('Please enter both username and password.');
      return;
    }
    setLoading(true);
    const res = await adminLogin(username.trim(), password);
    setLoading(false);
    if (res.success) {
      try {
        sessionStorage.setItem('smartdine_admin_user', res.username || username.trim());
      } catch {}
      toast.success('Signed in to SmartDine Staff Portal.');
      onLoginSuccess(res.username || username.trim());
    } else {
      toast.error(res.error || 'Invalid credentials');
    }
  };

  return (
    <div className="min-h-screen bg-[#FFFDF6] flex flex-col items-center justify-center px-4">
      <div className="w-full max-w-md bg-white rounded-card-sm border border-surface-border shadow-soft overflow-hidden">
        <div className="bg-primary text-white px-6 py-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center">
            <UtensilsCrossed className="w-5 h-5 text-secondary" />
          </div>
          <div>
            <h1 className="text-base font-black font-heading">The Royal Mughal Court</h1>
            <p className="text-[11px] font-bold tracking-wider uppercase text-secondary">
              POWERED BY SMARTDINE · STAFF PORTAL
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div className="flex items-center gap-2 text-xs font-bold text-tertiary/70">
            <Lock className="w-4 h-4 text-primary" />
            <span>Restricted Access · Authorized Staff Only</span>
          </div>

          <div>
            <label className="block text-xs font-bold text-tertiary mb-1">Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="admin"
              className="w-full px-3.5 py-2.5 rounded-xl bg-surface-muted border border-surface-border text-sm text-tertiary focus:outline-none focus:border-primary"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-tertiary mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full px-3.5 py-2.5 rounded-xl bg-surface-muted border border-surface-border text-sm text-tertiary focus:outline-none focus:border-primary"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 rounded-full bg-primary hover:bg-primary-600 disabled:opacity-50 text-white font-bold text-sm flex items-center justify-center gap-2 shadow-elevated transition-all"
          >
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
            <span>{loading ? 'Signing in...' : 'Sign In to Portal'}</span>
          </button>
        </form>
      </div>
    </div>
  );
};
