import React, { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { MousePointer2, ChevronRight, Shield, Menu } from 'lucide-react';
import Upload from './pages/Upload';
import Dashboard from './pages/Dashboard';

gsap.registerPlugin(ScrollTrigger);

// --- Navbar ---
const Navbar = () => {
  const navRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      ScrollTrigger.create({
        start: 'top -50',
        end: 99999,
        toggleClass: { className: 'nav-scrolled', targets: navRef.current }
      });
    });
    return () => ctx.revert();
  }, []);

  return (
    <nav ref={navRef} className="fixed top-6 left-1/2 -translate-x-1/2 z-50 w-[90%] max-w-5xl rounded-full px-6 py-4 transition-all duration-500 flex justify-between items-center bg-transparent border border-transparent [&.nav-scrolled]:bg-background/80 [&.nav-scrolled]:backdrop-blur-xl [&.nav-scrolled]:border-white/10">
      <div className="font-sans font-bold text-xl tracking-tight text-text-light flex items-center gap-2">
        <Shield className="w-5 h-5 text-accent" />
        Fairlytics AI
      </div>
      <div className="hidden md:flex gap-8 text-sm font-medium text-text-muted">
        <a href="#features" className="hover:text-text-light hover:-translate-y-[1px] transition-all">Features</a>
        <a href="#philosophy" className="hover:text-text-light hover:-translate-y-[1px] transition-all">Philosophy</a>
        <a href="#protocol" className="hover:text-text-light hover:-translate-y-[1px] transition-all">Protocol</a>
      </div>
      <button 
        onClick={() => document.getElementById('upload-section')?.scrollIntoView({ behavior: 'smooth' })}
        className="hidden md:block magnetic-btn bg-accent text-background px-5 py-2.5 rounded-full text-sm font-bold tracking-wide"
      >
        Get Your AI Audit
      </button>
      <button className="md:hidden text-text-light">
        <Menu className="w-6 h-6" />
      </button>
    </nav>
  );
};

// --- Hero ---
const Hero = () => {
  const heroRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      gsap.from('.hero-text', {
        y: 40,
        opacity: 0,
        duration: 1,
        stagger: 0.08,
        ease: 'power3.out',
        delay: 0.2
      });
    }, heroRef);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={heroRef} className="relative h-[100dvh] w-full flex flex-col justify-end pb-24 px-6 md:px-16 overflow-hidden">
      <div className="absolute inset-0 z-[-2]">
        <img 
          src="https://images.unsplash.com/photo-1541888086225-f6404f45afba?q=80&w=2800&auto=format&fit=crop" 
          alt="Dark Editorial Architecture" 
          className="w-full h-full object-cover object-center opacity-80"
        />
      </div>
      <div className="absolute inset-0 z-[-1] bg-gradient-to-t from-background via-background/80 to-transparent"></div>
      
      <div className="max-w-4xl z-10">
        <h1 className="hero-text font-sans font-bold text-3xl md:text-5xl text-text-muted mb-2 tracking-tight">
          Compliance meets
        </h1>
        <h2 className="hero-text font-serif italic font-bold text-7xl md:text-9xl text-accent mb-8 leading-[0.9]">
          Precision.
        </h2>
        <p className="hero-text font-mono text-base md:text-lg text-text-light/80 max-w-xl mb-10 leading-relaxed">
          Making AI fair, transparent, and compliant with global regulations. We deliver high-stakes confidence for your algorithmic decisions.
        </p>
        <button 
          onClick={() => document.getElementById('upload-section')?.scrollIntoView({ behavior: 'smooth' })}
          className="hero-text magnetic-btn bg-accent text-background px-8 py-4 rounded-full text-lg font-bold tracking-wide flex items-center gap-2 group"
        >
          Get Your AI Audit
          <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
        </button>
      </div>
    </section>
  );
};

// --- Features ---
const DiagnosticShuffler = () => {
  const [cards, setCards] = useState([
    { id: 1, title: 'Demographic Parity', val: '0.98', status: 'Pass' },
    { id: 2, title: 'Equalized Odds', val: '0.95', status: 'Pass' },
    { id: 3, title: 'Disparate Impact', val: '1.02', status: 'Optimal' }
  ]);

  useEffect(() => {
    const interval = setInterval(() => {
      setCards(prev => {
        const newCards = [...prev];
        const last = newCards.pop();
        newCards.unshift(last);
        return newCards;
      });
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="glass-card p-8 h-80 flex flex-col relative overflow-hidden group">
      <h3 className="font-sans font-bold text-xl mb-2 text-text-light">Bias Detection</h3>
      <p className="text-text-muted text-sm mb-6">Detect and fix bias in AI models across all sensitive attributes.</p>
      
      <div className="relative flex-1 mt-4">
        {cards.map((c, i) => (
          <div 
            key={c.id} 
            className="absolute left-0 right-0 bg-surface-dark border border-white/10 rounded-2xl p-4 flex justify-between items-center transition-all duration-700 ease-[cubic-bezier(0.34,1.56,0.64,1)]"
            style={{
              transform: `translateY(${i * 20}px) scale(${1 - i * 0.05})`,
              opacity: 1 - i * 0.3,
              zIndex: 3 - i
            }}
          >
            <div>
              <div className="font-mono text-xs text-text-muted mb-1">METRIC</div>
              <div className="font-sans font-medium text-sm text-text-light">{c.title}</div>
            </div>
            <div className="text-right">
              <div className="font-mono font-bold text-accent">{c.val}</div>
              <div className="text-[10px] uppercase tracking-wider text-green-400">{c.status}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const TelemetryTypewriter = () => {
  const [text, setText] = useState('');
  const fullText = "INITIALIZING COMPLIANCE SCAN...\n> CHECKING EU AI ACT REQUIREMENTS...\n> ARTICLE 10 (DATA GOVERNANCE): PASS\n> ARTICLE 15 (ROBUSTNESS): PASS\n> ARTICLE 14 (HUMAN OVERSIGHT): VERIFIED\nSTATUS: FULLY COMPLIANT.";

  useEffect(() => {
    let i = 0;
    const interval = setInterval(() => {
      setText(fullText.substring(0, i));
      i++;
      if (i > fullText.length) i = 0; // Loop for demo
    }, 50);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="glass-card p-8 h-80 flex flex-col">
      <div className="flex justify-between items-center mb-6">
        <h3 className="font-sans font-bold text-xl text-text-light">EU AI Act Ready</h3>
        <div className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-accent"></span>
          </span>
          <span className="font-mono text-[10px] tracking-widest text-accent uppercase">Live Feed</span>
        </div>
      </div>
      <p className="text-text-muted text-sm mb-6">Ensure compliance with the EU AI Act and global frameworks.</p>
      
      <div className="bg-black/50 rounded-xl p-4 flex-1 border border-white/5 font-mono text-xs text-text-light/80 whitespace-pre-wrap overflow-hidden">
        {text}<span className="inline-block w-2 h-3 bg-accent ml-1 animate-pulse"></span>
      </div>
    </div>
  );
};

const CursorProtocolScheduler = () => {
  const cursorRef = useRef(null);
  const containerRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      const tl = gsap.timeline({ repeat: -1, repeatDelay: 1 });
      
      tl.to(cursorRef.current, { x: 80, y: 40, duration: 1, ease: "power2.inOut" })
        .to(cursorRef.current, { scale: 0.8, duration: 0.1, yoyo: true, repeat: 1 }) // Click
        .to('.day-cell-3', { backgroundColor: '#C9A84C', color: '#0D0D12', duration: 0.2 }, "-=0.1")
        .to(cursorRef.current, { x: 160, y: 120, duration: 1, ease: "power2.inOut" }, "+=0.5")
        .to(cursorRef.current, { scale: 0.8, duration: 0.1, yoyo: true, repeat: 1 })
        .to('.action-btn', { scale: 0.95, duration: 0.1, yoyo: true, repeat: 1 }, "-=0.1")
        .to(cursorRef.current, { opacity: 0, duration: 0.3 }, "+=0.5")
        .set(cursorRef.current, { x: 0, y: 0 })
        .set('.day-cell-3', { backgroundColor: 'transparent', color: '#A1A1AA' })
        .to(cursorRef.current, { opacity: 1, duration: 0.3 });
    }, containerRef);
    return () => ctx.revert();
  }, []);

  const days = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];

  return (
    <div ref={containerRef} className="glass-card p-8 h-80 flex flex-col relative overflow-hidden">
      <h3 className="font-sans font-bold text-xl mb-2 text-text-light">Explainable Trust</h3>
      <p className="text-text-muted text-sm mb-6">Build trust with transparent and explainable AI decisions.</p>
      
      <div className="flex-1 relative mt-4">
        <div className="flex justify-between mb-8">
          {days.map((d, i) => (
            <div key={i} className={`w-8 h-8 rounded-lg flex items-center justify-center font-mono text-xs font-bold text-text-muted border border-white/5 day-cell-${i}`}>
              {d}
            </div>
          ))}
        </div>
        
        <div className="flex justify-end">
          <div className="action-btn bg-surface-dark border border-white/10 px-4 py-2 rounded-lg font-sans text-xs font-medium text-text-light">
            Generate Report
          </div>
        </div>

        <MousePointer2 
          ref={cursorRef} 
          className="absolute top-0 left-0 w-6 h-6 text-white drop-shadow-md z-10" 
          fill="black"
        />
      </div>
    </div>
  );
};

// --- Philosophy ---
const Philosophy = () => {
  const textRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      gsap.from('.phil-text', {
        scrollTrigger: {
          trigger: textRef.current,
          start: 'top 70%',
        },
        y: 40,
        opacity: 0,
        duration: 1,
        stagger: 0.2,
        ease: 'power3.out'
      });
    }, textRef);
    return () => ctx.revert();
  }, []);

  return (
    <section id="philosophy" className="relative py-40 px-6 md:px-16 bg-[#08080C] overflow-hidden">
      <div className="absolute inset-0 z-0 opacity-10">
        <img 
          src="https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?q=80&w=2564&auto=format&fit=crop" 
          alt="Texture" 
          className="w-full h-full object-cover"
        />
      </div>
      
      <div ref={textRef} className="relative z-10 max-w-5xl mx-auto flex flex-col items-center text-center">
        <p className="phil-text font-sans text-xl md:text-2xl text-text-muted mb-8 font-medium">
          Most AI auditing focuses on: reactive compliance.
        </p>
        <p className="phil-text font-serif italic font-bold text-5xl md:text-7xl text-text-light leading-tight">
          We focus on: <br/><span className="text-accent">proactive fairness.</span>
        </p>
      </div>
    </section>
  );
};

// --- Protocol (Sticky Stacking) ---
const Protocol = () => {
  const containerRef = useRef(null);

  useEffect(() => {
    const ctx = gsap.context(() => {
      const cards = gsap.utils.toArray('.stack-card');
      
      cards.forEach((card, i) => {
        if (i === cards.length - 1) return; // Last card doesn't pin
        
        ScrollTrigger.create({
          trigger: card,
          start: 'top 20%',
          endTrigger: containerRef.current,
          end: 'bottom bottom',
          pin: true,
          pinSpacing: false,
          animation: gsap.to(card, {
            scale: 0.9,
            opacity: 0.5,
            filter: 'blur(10px)',
            ease: 'none'
          }),
          scrub: true,
        });
      });
    }, containerRef);
    return () => ctx.revert();
  }, []);

  const steps = [
    { num: '01', title: 'Data Ingestion & Profiling', desc: 'Securely connect datasets. We map sensitive attributes and establish baseline statistical profiles.' },
    { num: '02', title: 'Bias Identification Engine', desc: 'Run multi-dimensional fairness metrics (Equalized Odds, Demographic Parity) to pinpoint disparity.' },
    { num: '03', title: 'Mitigation & Certification', desc: 'Apply reweighting algorithms and generate cryptographic audit trails for EU AI Act compliance.' }
  ];

  return (
    <section id="protocol" ref={containerRef} className="py-32 px-6 md:px-16 max-w-4xl mx-auto relative">
      <div className="mb-24">
        <h2 className="font-serif italic font-bold text-5xl md:text-6xl text-text-light mb-4">The Protocol.</h2>
        <p className="font-mono text-text-muted">A systematic approach to model validation.</p>
      </div>

      <div className="space-y-32">
        {steps.map((step, i) => (
          <div key={i} className="stack-card bg-[#111118] border border-white/5 rounded-[3rem] p-12 md:p-16 shadow-2xl h-[60vh] flex flex-col justify-center relative overflow-hidden">
            <div className="absolute top-12 right-12 font-mono text-8xl font-bold text-white/[0.02]">{step.num}</div>
            
            <div className="relative z-10 max-w-xl">
              <div className="font-mono text-accent text-sm tracking-widest mb-6">PHASE {step.num}</div>
              <h3 className="font-sans font-bold text-3xl md:text-4xl text-text-light mb-6">{step.title}</h3>
              <p className="text-text-muted text-lg leading-relaxed">{step.desc}</p>
            </div>
            
            {i === 0 && (
              <svg className="absolute bottom-0 right-0 w-96 h-96 opacity-10 text-accent animate-spin-slow" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="40" stroke="currentColor" strokeWidth="1" fill="none" strokeDasharray="4 4" />
                <circle cx="50" cy="50" r="20" stroke="currentColor" strokeWidth="2" fill="none" />
              </svg>
            )}
            {i === 1 && (
              <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.02)_1px,transparent_1px)] bg-[size:100%_20px] pointer-events-none"></div>
            )}
          </div>
        ))}
      </div>
    </section>
  );
};

// --- Footer ---
const Footer = () => {
  return (
    <footer className="mt-12 bg-[#050508] rounded-t-[4rem] pt-24 pb-12 px-6 md:px-16 border-t border-white/5 relative z-20">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-start gap-16 mb-24">
        
        <div className="max-w-sm">
          <div className="font-serif italic font-bold text-3xl text-text-light mb-6">Fairlytics AI</div>
          <p className="text-text-muted mb-8">Making AI fair, transparent, and compliant with global regulations.</p>
        </div>
        
        <div className="flex gap-16">
          <div>
            <h4 className="font-mono text-xs tracking-widest text-text-light mb-6 uppercase">Platform</h4>
            <div className="flex flex-col gap-4 text-text-muted text-sm">
              <a href="#" className="hover:text-accent transition-colors">Audits</a>
              <a href="#" className="hover:text-accent transition-colors">Compliance</a>
            </div>
          </div>
        </div>

      </div>
      
      <div className="max-w-7xl mx-auto pt-8 border-t border-white/5 flex flex-col md:flex-row justify-between items-center gap-4">
        <p className="text-text-muted text-xs">&copy; 2026 Fairlytics AI. All rights reserved.</p>
        
        <div className="flex items-center gap-2 bg-white/5 px-3 py-1.5 rounded-full border border-white/5">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-500 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
          </span>
          <span className="font-mono text-[10px] text-text-muted uppercase tracking-wider">System Operational</span>
        </div>
      </div>
    </footer>
  );
};

export default function App() {
  const [sessionId, setSessionId] = useState(null);

  if (sessionId) {
    return (
      <div className="w-full bg-background min-h-screen">
        <nav className="p-6 border-b border-white/10 flex justify-between items-center bg-[#050508]">
           <div className="font-sans font-bold text-xl tracking-tight text-text-light flex items-center gap-2">
              <Shield className="w-5 h-5 text-accent" />
              Fairlytics AI
           </div>
           <button onClick={() => setSessionId(null)} className="font-mono text-xs text-text-muted hover:text-text-light uppercase tracking-wider">
             New Audit
           </button>
        </nav>
        <Dashboard sessionId={sessionId} />
      </div>
    );
  }

  return (
    <div className="w-full">
      <Navbar />
      <Hero />
      <section id="features" className="py-32 px-6 md:px-16 max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <DiagnosticShuffler />
          <TelemetryTypewriter />
          <CursorProtocolScheduler />
        </div>
      </section>
      
      <Upload onConfigured={setSessionId} />
      
      <Philosophy />
      <Protocol />
      <Footer />
    </div>
  );
}
