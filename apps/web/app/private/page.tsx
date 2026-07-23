"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function PrivatePage() {
  const [token, setToken] = useState("");
  const [data, setData] = useState("尚未读取");

  async function load() {
    const res = await fetch(`${API_BASE}/api/private/applications`, { headers: { Authorization: `Bearer ${token}` } });
    setData(res.ok ? JSON.stringify(await res.json(), null, 2) : "未授权，私人投递记录不会公开返回。");
  }

  return (
    <div className="card">
      <div className="section-title"><h1>私人投递</h1></div>
      <p className="muted">此页只通过私人 token 访问 API；匿名访问者不能读取或修改投递记录。</p>
      <div className="form-grid">
        <label className="full">Private Token<input type="password" value={token} onChange={(e) => setToken(e.target.value)} /></label>
        <button className="button" type="button" onClick={load}>读取投递记录</button>
      </div>
      <pre>{data}</pre>
    </div>
  );
}
