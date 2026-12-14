import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Lock, Eye, EyeOff, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import "../styles/login.css";

const ResetPasswordConfirmPage = () => {
  const { uid, token } = useParams();
  const navigate = useNavigate();
  const [passwords, setPasswords] = useState({ nova_senha: '', confirmar_senha: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ type: '', message: '' });

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (passwords.nova_senha !== passwords.confirmar_senha) {
      setStatus({ type: 'error', message: 'As senhas não coincidem.' });
      return;
    }

    setLoading(true);
    try {
      await api.post(`/api/auth/password-reset-confirm/${uid}/${token}/`, {
        new_password1: passwords.nova_senha,
        new_password2: passwords.confirmar_senha
      });
      setStatus({ type: 'success', message: 'Senha alterada com sucesso! Redirecionando...' });
      setTimeout(() => navigate('/login'), 3000);
    } catch (err) {
      setStatus({ type: 'error', message: err.response?.data?.error || err.response?.data?.detail || 'O link expirou ou é inválido. Solicite uma nova recuperação.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-form-container" style={{ width: '100%', maxWidth: '500px', margin: '0 auto' }}>
          <div className="login-form-wrapper">
            <h2 className="form-title">Nova Senha</h2>
            <p className="form-subtitle">Digite sua nova senha abaixo.</p>

            {status.message && (
              <div className={`alert alert-${status.type === 'error' ? 'error' : 'success'}`} style={{ marginBottom: '1.5rem', padding: '1rem', borderRadius: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem', background: status.type === 'success' ? '#ecfdf5' : '#fef2f2', color: status.type === 'success' ? '#059669' : '#b91c1c' }}>
                {status.type === 'success' ? <CheckCircle2 size={20} /> : <AlertCircle size={20} />}
                <span>{status.message}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="login-form">
              <div className="form-group">
                <label className="form-label">Nova Senha</label>
                <div className="input-wrapper">
                  <Lock size={20} className="input-icon" />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Mínimo 8 caracteres"
                    className="form-input"
                    value={passwords.nova_senha}
                    onChange={(e) => setPasswords({...passwords, nova_senha: e.target.value})}
                    required
                  />
                  <button type="button" onClick={() => setShowPassword(!showPassword)} className="toggle-password">
                    {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                  </button>
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Confirmar Nova Senha</label>
                <div className="input-wrapper">
                  <Lock size={20} className="input-icon" />
                  <input
                    type={showPassword ? 'text' : 'password'}
                    placeholder="Repita a nova senha"
                    className="form-input"
                    value={passwords.confirmar_senha}
                    onChange={(e) => setPasswords({...passwords, confirmar_senha: e.target.value})}
                    required
                  />
                </div>
              </div>

              <button type="submit" className="submit-btn" disabled={loading}>
                {loading ? <Loader2 className="animate-spin" size={20} /> : 'Redefinir Senha'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResetPasswordConfirmPage;