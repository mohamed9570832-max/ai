import React, { useEffect, useRef, useState } from 'react';
import { Bot, Send, Sparkles, ShieldCheck, LoaderCircle, Trash2 } from 'lucide-react';

function readToken() {
  const params = new URLSearchParams(window.location.hash.slice(1));
  const token = params.get('token') || '';
  if (token) {
    try { sessionStorage.setItem('barq_ai_token', token); } catch {}
    // Remove the secret from the visible address bar after it is stored for this tab.
    history.replaceState(null, '', window.location.pathname + window.location.search);
    return token;
  }
  try { return sessionStorage.getItem('barq_ai_token') || ''; } catch { return ''; }
}

export default function App() {
  const [token] = useState(readToken);
  const [messages, setMessages] = useState([{ role: 'assistant', content: 'هلا! أنا برق AI ☀️ اسألني اللي تبيه.' }]);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState('checking');
  const endRef = useRef(null);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages, busy]);
  useEffect(() => {
    if (!token) { setStatus('missing'); return; }
    fetch('/api/status', { headers: { Authorization: `Bearer ${token}` } })
      .then(async r => { if (!r.ok) throw new Error('auth'); return r.json(); })
      .then(d => setStatus(d.model_loaded ? 'ready' : 'loading'))
      .catch(() => setStatus('invalid'));
  }, [token]);
  async function send() {
    const text = input.trim();
    if (!text || busy || status !== 'ready') return;
    const next = [...messages, { role: 'user', content: text }];
    setMessages(next); setInput(''); setBusy(true);
    try {
      const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }, body: JSON.stringify({ messages: next.slice(-18), max_tokens: 512 }) });
      const data = await r.json();
      if (!r.ok) throw new Error(data.detail || `HTTP ${r.status}`);
      setMessages([...next, { role: 'assistant', content: data.reply || 'ما وصلني رد نصي.' }]);
    } catch (e) { setMessages([...next, { role: 'assistant', content: `صار خطأ: ${e.message}` }]); }
    finally { setBusy(false); }
  }
  const statusText = { checking: 'نتحقق من الاتصال…', missing: 'رابط الدخول ناقص — افتح الرابط الكامل من GitHub Actions Summary.', invalid: 'رمز الدخول غير صالح أو من تشغيل سابق. افتح الرابط الجديد من Summary.', loading: 'النموذج يجهز…', ready: 'متصل على GitHub Runner' }[status];
  return <main className="shell">
    <header className="top"><div className="brand"><div className="logo"><Bot size={23}/></div><div><b>برق AI</b><small>مساعدك الذكي السحابي</small></div></div><div className={`connection ${status}`}><i/>{statusText}</div></header>
    <section className="hero"><div className="spark"><Sparkles size={18}/> BARQ CLOUD AI</div><h1>وش ودك تعرف <span>اليوم؟</span></h1><p>محادثة ذكاء اصطناعي تعمل على موارد GitHub Actions السحابية.</p></section>
    <section className="chat"><div className="chatHead"><span><ShieldCheck size={16}/> محادثة خاصة بالرابط</span><button title="مسح المحادثة" onClick={() => setMessages([{role:'assistant',content:'تم مسح المحادثة. وش عندك؟'}])}><Trash2 size={16}/></button></div>
      <div className="messages">{messages.map((m,i)=><div className={`msg ${m.role}`} key={i}><div className="avatar">{m.role==='assistant'?<Bot size={17}/>: 'أنت'}</div><div className="bubble">{m.content}</div></div>)}{busy&&<div className="msg assistant"><div className="avatar"><Bot size={17}/></div><div className="bubble typing"><LoaderCircle size={16}/> برق يفكر…</div></div>}<div ref={endRef}/></div>
      <div className="composer"><textarea value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}}} placeholder="اكتب رسالتك هنا…" disabled={status!=='ready'||busy}/><button onClick={send} disabled={!input.trim()||busy||status!=='ready'}><Send size={18}/></button></div>
      <footer>Enter للإرسال · Shift + Enter لسطر جديد · النموذج Qwen 0.5B</footer>
    </section><div className="footnote">تشغيل واستدلال على GitHub-hosted runner <span>•</span> لا يستخدم موارد جهازك</div>
  </main>;
}