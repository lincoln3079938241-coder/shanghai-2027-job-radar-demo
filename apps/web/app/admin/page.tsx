"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function AdminPage() {
  const [token, setToken] = useState("");
  const [message, setMessage] = useState("");

  async function triggerCrawl() {
    const res = await fetch(`${API_BASE}/api/admin/crawl`, { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    setMessage(res.ok ? JSON.stringify(await res.json()) : "未授权或触发失败");
  }

  return (
    <div className="card">
      <div className="section-title"><h1>管理页面</h1></div>
      <p className="muted">需要管理口令。公开访问者无法审核提交、添加来源或触发抓取。</p>
      <div className="form-grid">
        <label className="full">Admin Token<input type="password" value={token} onChange={(e) => setToken(e.target.value)} /></label>
        <button className="button" type="button" onClick={triggerCrawl}>手动触发来源检查</button>
      </div>
      {message ? <p>{message}</p> : null}
    </div>
  );
}
