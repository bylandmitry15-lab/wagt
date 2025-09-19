
import React, { useEffect, useState } from 'react'
import { dict, useLang, setLang } from './i18n'
import { theme } from './theme'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function Login({ onAuth }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const submit = async (e) => {
    e.preventDefault()
    const body = new URLSearchParams()
    body.append('username', email)
    body.append('password', password)
    try {
      const res = await fetch(`${API}/api/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body
      })
      const data = await res.json()
      if (res.ok) onAuth({token: data.access_token, email})
      else alert(data.detail || 'Ошибка авторизации')
    } catch (e) { alert('Сеть недоступна') }
  }
  return (
    <form onSubmit={submit} style={{display:'grid',gap:8,maxWidth:360}}>
      <h2>Вход</h2>
      <input placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
      <input type="password" placeholder="Пароль" value={password} onChange={e=>setPassword(e.target.value)} />
      <button>Войти</button>
    </form>
  )
}

function Register() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const submit = async (e) => {
    e.preventDefault()
    try {
      const res = await fetch(`${API}/api/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({email, password})
      })
      const data = await res.json()
      if (res.ok) alert('Готово! Теперь войдите.'); else alert(data.detail || 'Ошибка регистрации')
    } catch (e) { alert('Сеть недоступна') }
  }
  return (
    <form onSubmit={submit} style={{display:'grid',gap:8,maxWidth:360}}>
      <h2>Регистрация</h2>
      <input placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
      <input type="password" placeholder="Пароль" value={password} onChange={e=>setPassword(e.target.value)} />
      <button>Создать аккаунт</button>
    </form>
  )
}

function Dashboard({ token }) {
  const [list, setList] = useState([])
  const [form, setForm] = useState({amount:'',currency:'USD',country:'AE',description:''})
  const [loading, setLoading] = useState(false)

  const fetchList = async () => {
    const res = await fetch(`${API}/api/payments`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    const data = await res.json()
    if (res.ok) setList(data)
  }

  useEffect(()=>{ fetchList() }, [])

  const createPayment = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const res = await fetch(`${API}/api/payments`, {
        method: 'POST',
        headers: { 'Content-Type':'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({...form, amount: parseFloat(form.amount || '0')})
      })
      const data = await res.json()
      if (res.ok) { setForm({amount:'',currency:'USD',country:'AE',description:''}); fetchList() }
      else alert(data.detail || 'Ошибка создания заявки')
    } finally { setLoading(false) }
  }

  const createInvoice = async (paymentId) => {
    const res = await fetch(`${API}/api/invoices/${paymentId}/invoice`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` }
    })
    const data = await res.json()
    if (res.ok) {
      window.open(`${API}/api/invoices/${data.id}/pdf`, '_blank')
    } else {
      alert(data.detail || 'Ошибка генерации инвойса')
    }
  }

  return (
    <div style={{display:'grid', gap:20}}>
      <h2>Ваши заявки</h2>
      <form onSubmit={createPayment} style={{display:'grid',gap:8,maxWidth:520}}>
        <input placeholder="Сумма" value={form.amount} onChange={e=>setForm({...form,amount:e.target.value})} />
        <input placeholder="Валюта (USD/EUR/AED...)" value={form.currency} onChange={e=>setForm({...form,currency:e.target.value})} />
        <input placeholder="Страна (AE, RU, KZ...)" value={form.country} onChange={e=>setForm({...form,country:e.target.value})} />
        <textarea placeholder="Описание" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}></textarea>
        <button disabled={loading}>{loading?'Создаём...':'Создать заявку'}</button>
      </form>
      <table border="1" cellPadding="6">
        <thead>
          <tr><th>ID</th><th>Сумма</th><th>Валюта</th><th>Страна</th><th>Статус</th><th>Создано</th><th>Инвойс</th></tr>
        </thead>
        <tbody>
          {list.map(p => (
            <tr key={p.id}>
              <td>{p.id}</td><td>{p.amount}</td><td>{p.currency}</td><td>{p.country}</td><td>{p.status}</td><td>{new Date(p.created_at).toLocaleString()}</td>
              <td><button onClick={()=>createInvoice(p.id)}>PDF</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function Tickets({ token }) {
  const [list, setList] = useState([])
  const [subject, setSubject] = useState('')
  const [message, setMessage] = useState('')
  const [active, setActive] = useState(null)
  const [thread, setThread] = useState([])
  const load = async () => {
    const res = await fetch(`${API}/api/support/tickets`, { headers: {Authorization:`Bearer ${token}`}})
    const data = await res.json()
    if (res.ok) setList(data)
  }
  useEffect(()=>{ load() }, [])

  const createTicket = async (e) => {
    e.preventDefault()
    const res = await fetch(`${API}/api/support/tickets`, {
      method:'POST',
      headers:{'Content-Type':'application/json', Authorization:`Bearer ${token}`},
      body: JSON.stringify({subject, message})
    })
    if (res.ok) { setSubject(''); setMessage(''); load() }
  }

  const openTicket = async (id) => {
    setActive(id)
    const res = await fetch(`${API}/api/support/tickets/${id}`, { headers:{Authorization:`Bearer ${token}`}})
    const data = await res.json()
    if (res.ok) setThread(data.messages)
  }

  const reply = async (text) => {
    const res = await fetch(`${API}/api/support/tickets/${active}/messages`, {
      method:'POST',
      headers:{'Content-Type':'application/json', Authorization:`Bearer ${token}`},
      body: JSON.stringify({message: text})
    })
    if (res.ok) openTicket(active)
  }

  return (
    <div style={{display:'grid', gap:16}}>
      <h2>Поддержка</h2>
      <form onSubmit={createTicket} style={{display:'grid',gap:8,maxWidth:520}}>
        <input placeholder="Тема" value={subject} onChange={e=>setSubject(e.target.value)} />
        <textarea placeholder="Сообщение" value={message} onChange={e=>setMessage(e.target.value)}></textarea>
        <button>Создать тикет</button>
      </form>

      <div style={{display:'grid', gridTemplateColumns:'1fr 2fr', gap:16}}>
        <div>
          <h3>Мои тикеты</h3>
          <ul>
            {list.map(t => <li key={t.id}><button onClick={()=>openTicket(t.id)}>#{t.id} {t.subject} [{t.status}]</button></li>)}
          </ul>
        </div>
        <div>
          <h3>Переписка</h3>
          <div style={{border:'1px solid #ccc', padding:8, minHeight:120}}>
            {thread.map(m => <div key={m.id} style={{marginBottom:8}}>
              <b>{m.user_id ? 'Вы' : 'Саппорт'}</b>: {m.message} <small>({new Date(m.created_at).toLocaleString()})</small>
            </div>)}
          
          </div>
          {active && <div style={{marginTop:8}}>
            <ReplyBox onSend={reply} />
            <AttachmentBox token={token} ticketId={active} />
          </div>}

        </div>
      </div>
    </div>
  )
}

function ReplyBox({ onSend }) {
  const [text, setText] = useState('')
  return (
    <div style={{display:'grid',gridTemplateColumns:'1fr auto', gap:8, marginTop:8}}>
      <input value={text} onChange={e=>setText(e.target.value)} placeholder="Ваш ответ..." />
      <button onClick={()=>{ onSend(text); setText('') }}>Отправить</button>
    </div>
  )
}

function Admin({ token }) {
  const [payments, setPayments] = useState([])
  const [tickets, setTickets] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [from, setFrom] = useState('')
  const [to, setTo] = useState('')
  const load = async () => {
    let url = `${API}/api/admin/payments`
    const qs = []
    if (statusFilter) qs.push(`status=${encodeURIComponent(statusFilter)}`)
    if (from) qs.push(`date_from=${encodeURIComponent(from)}`)
    if (to) qs.push(`date_to=${encodeURIComponent(to)}`)
    if (qs.length) url += '?' + qs.join('&')
    const res1 = await fetch(url, { headers:{Authorization:`Bearer ${token}`}})
    const data1 = await res1.json()
    if (res1.ok) setPayments(data1)
    const res2 = await fetch(`${API}/api/admin/tickets`, { headers:{Authorization:`Bearer ${token}`}})
    const data2 = await res2.json()
    if (res2.ok) setTickets(data2)
  }
  useEffect(()=>{ load() }, [statusFilter, from, to])

  const setStatus = async (id, status) => {
    const url = `${API}/api/admin/payments/${id}/status?status=${encodeURIComponent(status)}`
    const res = await fetch(url, { method:'PATCH', headers:{Authorization:`Bearer ${token}`}})
    if (res.ok) load(); else alert('Ошибка статуса')
  }

  const reply = async (id, message) => {
    const res = await fetch(`${API}/api/admin/tickets/${id}/reply`, {
      method:'POST',
      headers:{'Content-Type':'application/json', Authorization:`Bearer ${token}`},
      body: JSON.stringify({message})
    })
    if (res.ok) alert('Ответ отправлен'); else alert('Ошибка ответа')
  }

  const download = (fmt) => {
    let url = `${API}/api/admin/payments/export.${fmt}`
    const qs = []
    if (statusFilter) qs.push(`status=${encodeURIComponent(statusFilter)}`)
    if (from) qs.push(`date_from=${encodeURIComponent(from)}`)
    if (to) qs.push(`date_to=${encodeURIComponent(to)}`)
    if (qs.length) url += '?' + qs.join('&')
    window.open(url, '_blank')
  }

  return (
    <div style={{display:'grid', gap:16}}>
      <h2>Админ-панель</h2>
      <h3>Все платежи</h3>
      <table border="1" cellPadding="6">
        <thead><tr><th>ID</th><th>User</th><th>Сумма</th><th>Валюта</th><th>Страна</th><th>Статус</th><th>→</th></tr></thead>
        <tbody>
          {payments.map(p => (
            <tr key={p.id}>
              <td>{p.id}</td><td>{p.user_id || ''}</td><td>{p.amount}</td><td>{p.currency}</td><td>{p.country}</td><td>{p.status}</td>
              <td>
                <select defaultValue={p.status} onChange={e=>setStatus(p.id, e.target.value)}>
                  <option>new</option><option>processing</option><option>paid</option><option>rejected</option>
                </select>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3>Тикеты</h3>
      <ul>
        {tickets.map(t => <li key={t.id}>
          #{t.id} {t.subject} [{t.status}] 
          <ReplySmall onSend={(msg)=>reply(t.id, msg)} />
        </li>)}
      </ul>
    </div>
  )
}

function ReplySmall({ onSend }) {
  const [txt,setTxt] = useState('')
  return (
    <span style={{marginLeft:8}}>
      <input value={txt} onChange={e=>setTxt(e.target.value)} placeholder="Ответ..." />
      <button onClick={()=>{ onSend(txt); setTxt('') }}>→</button>
    </span>
  )
}

export default function App(){
  const [auth, setAuth] = useState(null)
  const [tab, setTab] = useState('dashboard')
  const [adminMode, setAdminMode] = useState(false)
  const lang = useLang()
  const t = dict[lang] || dict.ru
  return (
    <div style={{display:'grid', gap:20, padding:20}}>
      <h1 style={{color:theme.primary}}>{theme.brandName} — {t.title}</h1>
      {!auth ? (<>
        <Login onAuth={setAuth} />
        <Register />
      </>) : (<>
        <div style={{display:'flex', gap:8}}>
          <button onClick={()=>setTab('dashboard')}>{t.createPayment}</button>
          <button onClick={()=>setTab('tickets')}>{t.tickets}</button>
          <div style={{marginLeft:'auto',display:'flex',gap:8,alignItems:'center'}}><select onChange={e=>setLang(e.target.value)} defaultValue={lang}><option value='ru'>RU</option><option value='en'>EN</option><option value='ar'>AR</option></select></div><label>
            <input type="checkbox" checked={adminMode} onChange={e=>setAdminMode(e.target.checked)} /> Admin
          </label>
          <button onClick={()=>setAuth(null)}>{t.logout}</button>
        </div>
        {tab==='dashboard' && <Dashboard token={auth.token} />}
        {tab==='tickets' && <Tickets token={auth.token} />}
        {adminMode && <Admin token={auth.token} />}
      </>)}
    </div>
  )
}


function AttachmentBox({ token, ticketId }) {
  const [file, setFile] = useState(null)
  const upload = async () => {
    if (!file) return
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch(`${API}/api/support/tickets/${ticketId}/attachments`, {
      method:'POST',
      headers:{ Authorization:`Bearer ${token}` },
      body: fd
    })
    if (res.ok) alert('Файл загружен'); else alert('Ошибка загрузки')
  }
  return (
    <div style={{display:'flex', gap:8, marginTop:8}}>
      <input type="file" onChange={e=>setFile(e.target.files?.[0] || null)} />
      <button onClick={upload}>Загрузить файл</button>
    </div>
  )
}
