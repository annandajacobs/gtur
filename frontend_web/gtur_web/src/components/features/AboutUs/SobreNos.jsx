import { Shield, Clock, Map, Users, Star, Route, CheckCircle2, MessageCircle } from "lucide-react";
import "./SobreNos.css";

const diferenciais = [
  {
    icon: Users,
    titulo: "Atendimento personalizado",
    descricao: "Cada viajante recebe atenção exclusiva do início ao fim da jornada.",
  },
  {
    icon: Shield,
    titulo: "Passeios 100% privativos",
    descricao: "Sua família ou grupo com total privacidade e liberdade.",
  },
  {
    icon: Star,
    titulo: "Mais de 10 anos de experiência",
    descricao: "Uma década realizando sonhos e criando memórias inesquecíveis em Alagoas.",
  },
  {
    icon: Map,
    titulo: "Conhecimento profundo da região",
    descricao: "Conheça os segredos e encantos que só quem vive Alagoas sabe.",
  },
  {
    icon: Clock,
    titulo: "Conforto, segurança e pontualidade",
    descricao: "Tranquilidade em cada detalhe para que você só precise curtir.",
  },
  {
    icon: Route,
    titulo: "Flexibilidade de roteiros",
    descricao: "Personalizamos cada passeio de acordo com o seu ritmo e desejo.",
  },
];

const numeros = [
  { valor: "10+", label: "Anos de experiência" },
  { valor: "1k+", label: "Viajantes atendidos" },
  { valor: "100%", label: "Passeios privativos" },
];

export default function SobreNos() {
  return (
    <section className="sobre-nos-section">

      <div className="sobre-nos-numeros">
        {numeros.map((n, i) => (
          <div key={i} className="numero-item">
            <span className="numero-valor">{n.valor}</span>
            <span className="numero-label">{n.label}</span>
          </div>
        ))}
      </div>

      <div className="sobre-nos-inner">

        <div className="sobre-nos-foto-col">
          <div className="sobre-nos-foto-wrapper">
            <img
              src="https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=700&q=80"
              alt="Paisagem deslumbrante de Alagoas"
              className="sobre-nos-foto"
            />
            
          </div>
        </div>

        <div className="sobre-nos-text">
          <span className="sobre-nos-label">Quem somos</span>
          <h2 className="sobre-nos-titulo">
            Não arrisque em sua viagem dos sonhos,{" "}
            <span className="sobre-nos-destaque">escolha a melhor experiência.</span>
          </h2>
          <p className="sobre-nos-descricao">
            Com 10 anos de experiência, já realizamos o sonho de milhares de pessoas que
            desejavam conhecer as maravilhas de Alagoas. Cada praia, cada cidade e cada
            atração guardam um cenário inesquecível. Oferecemos segurança, qualidade e
            conforto para que você possa aproveitar cada momento ao máximo.
          </p>

          <div className="sobre-nos-grid">
            {diferenciais.map((item, idx) => {
              const Icon = item.icon;
              return (
                <div key={idx} className="diferencial-card">
                  <div className="diferencial-icon">
                    <Icon size={18} strokeWidth={1.8} />
                  </div>
                  <div>
                    <h3 className="diferencial-titulo">{item.titulo}</h3>
                    <p className="diferencial-descricao">{item.descricao}</p>
                  </div>
                </div>
              );
            })}
          </div>

          <a
            href="https://wa.me/5582999999999"
            target="_blank"
            rel="noopener noreferrer"
            className="sobre-nos-cta"
          >
            <MessageCircle size={16} />
            Fale conosco no WhatsApp
          </a>
        </div>

      </div>
    </section>
  );
}