"use client";

import { FormEvent, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function SubmitPage() {
  const [message, setMessage] = useState("");

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const payload = {
      company_name: String(form.get("company_name") || ""),
      job_title: String(form.get("job_title") || ""),
      source_url: String(form.get("source_url") || ""),
      submitter_note: String(form.get("submitter_note") || ""),
      website: String(form.get("website") || "")
    };
    const res = await fetch(`${API_BASE}/api/submissions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    setMessage(res.ok ? "已提交，进入待审核队列。" : "提交失败，请检查链接格式和字段长度。");
  }

  return (
    <div className="card">
      <div className="section-title"><h1>提交线索</h1></div>
      <form className="form-grid" onSubmit={onSubmit}>
        <label>公司名称<input name="company_name" maxLength={200} required /></label>
        <label>职位名称<input name="job_title" maxLength={240} required /></label>
        <label className="full">链接<input name="source_url" type="url" maxLength={500} required /></label>
        <label className="full">备注<textarea name="submitter_note" maxLength={1000} /></label>
        <input name="website" style={{ display: "none" }} tabIndex={-1} autoComplete="off" />
        <button className="button" type="submit">提交待审核</button>
      </form>
      {message ? <p>{message}</p> : null}
    </div>
  );
}
