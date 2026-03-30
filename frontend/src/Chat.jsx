import React, { useEffect, useState } from 'react'

export default function Chat({ apiUrl, token, onLogout }) {
  const [chatId, setChatId] = useState(null)
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    async function bootstrap() {
      const res = await fetch(`${apiUrl}/chats`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (res.ok) {
        const chats = await res.json()
        if (chats.length > 0) {
          setChatId(chats[0].id)
          const msgRes = await fetch(`${apiUrl}/chats/${chats[0].id}/messages`, {
            headers: { Authorization: `Bearer ${token}` },
          })
          if (msgRes.ok) setMessages(await msgRes.json())
        }
      }
    }
    bootstrap()
  }, [apiUrl, token])

  async function send() {
    if (!message.trim() || loading) return
    const userText = message
    setMessage('')
    setLoading(true)
    setMessages((prev) => [...prev, { role: 'user', content: userText }])

    const res = await fetch(`${apiUrl}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ message: userText, chat_id: chatId }),
    })

    if (!res.ok) {
      setMessages((prev) => [...prev, { role: 'assistant', content: 'Error contacting backend.' }])
      setLoading(false)
      return
    }

    const data = await res.json()
    setChatId(data.chat_id)
    setMessages((prev) => [...prev, { role: 'assistant', content: data.reply, model: data.model_used }])
    setLoading(false)
  }

  return (
    <div className="chat-shell">
      <aside className="sidebar">
        <h2>ADAPTIVA</h2>
        <p>Adaptive memory enabled</p>
        <button onClick={onLogout}>Logout</button>
      </aside>
      <main className="chat-main">
        <div className="messages">
          {messages.map((m, idx) => (
            <div key={idx} className={`msg ${m.role}`}>
              <strong>{m.role === 'user' ? 'You' : 'AI'}:</strong> {m.content}
              {m.model && <small>{m.model}</small>}
            </div>
          ))}
          {loading && <div className="msg assistant">Thinking…</div>}
        </div>
        <div className="composer">
          <textarea value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Ask anything..." />
          <button onClick={send}>Send</button>
        </div>
      </main>
    </div>
  )
}
