import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Mail, ArrowLeft, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import { authService } from '../services/auth.service';
import "../styles/login.css"; // Reutilizamos o CSS do login para manter o padrão

const ForgotPasswordPage = () => {
  const [email, setEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email) {
      setError('Por favor, informe seu email.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await authService.requestPasswordReset(email);
      setSuccess(true);
    } catch (err) {
      setError(err.error || 'Erro ao processar solicitação. Verifique se o e-mail está correto.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-form-container" style={{ width: '100%', maxWidth: '500px', margin: '0 auto' }}>
          <div className="login-form-wrapper">
            <button onClick={() => navigate('/login')} className="back-btn" style={{ background: 'none', border: 'none', color: '#09acd3', display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer', marginBottom: '1.5rem', padding: 0 }}>
              <ArrowLeft size={18} /> Voltar para o Login
            </button>

            <h2 className="form-title">Recuperar Senha</h2>
            <p className="form-subtitle">
              {success 
                ? "As instruções foram enviadas para o seu e-mail." 
                : "Informe seu e-mail cadastrado para receber as instruções de recuperação."}
            </p>

            {error && (
              <div className="alert alert-error" style={{ marginBottom: '1.5rem' }}>
                <AlertCircle size={20} />
                <span>{error}</span>
              </div>
            )}

            {success ? (
              <div className="alert alert-success" style={{ background: '#ecfdf5', color: '#059669', padding: '1rem', borderRadius: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CheckCircle2 size={20} />
                <span>Verifique sua caixa de entrada (e o terminal do Django).</span>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="login-form">
                <div className="form-group">
                  <label htmlFor="email" className="form-label">Email</label>
                  <div className="input-wrapper">
                    <Mail size={20} className="input-icon" />
                    <input
                      type="email"
                      id="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="seu@email.com"
                      className="form-input"
                      disabled={loading}
                    />
                  </div>
                </div>

                <button type="submit" className="submit-btn" disabled={loading} style={{ marginTop: '1rem' }}>
                  {loading ? (
                    <>
                      <Loader2 className="animate-spin" size={20} />
                      <span style={{ marginLeft: '10px' }}>Enviando...</span>
                    </>
                  ) : (
                    'Enviar link de recuperação'
                  )}
                </button>
              </form>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ForgotPasswordPage;