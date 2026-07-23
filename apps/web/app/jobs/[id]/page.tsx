import { apiGet, Job } from "../../../lib/api";

export const dynamic = "force-dynamic";

export default async function JobDetailPage({ params }: { params: { id: string } }) {
  const job = await apiGet<Job | null>(`/api/jobs/${params.id}`, null);
  if (!job) return <div className="card">未找到岗位。</div>;
  return (
    <article className="grid">
      <div className="card">
        <div className="section-title">
          <div>
            <h1>{job.job_title}</h1>
            <p className="muted">{job.company?.company_name_cn} · {job.locations_raw} · {job.graduation_year || "毕业年份未明确"}</p>
          </div>
          {job.application_url ? <a className="button" href={job.application_url} target="_blank" rel="noreferrer">官方/来源投递</a> : null}
        </div>
        <p><span className="tag">{job.verification_status}</span> <span className="tag green">匹配 {job.match_score}</span> {job.is_demo ? <span className="tag amber">DEMO</span> : null}</p>
        <p>{job.match_explanation}</p>
      </div>
      <div className="grid two">
        <section className="card">
          <h2>JD</h2>
          <p>{job.job_description}</p>
          <h2>要求</h2>
          <p>{job.job_requirements}</p>
        </section>
        <aside className="card">
          <h2>来源与时间</h2>
          <p>来源：{job.source?.source_name || "未记录"}</p>
          <p>首次发现：{job.first_seen_at ? new Date(job.first_seen_at).toLocaleString("zh-CN") : "未记录"}</p>
          <p>最近确认：{job.last_seen_at ? new Date(job.last_seen_at).toLocaleString("zh-CN") : "未记录"}</p>
          <p>截止时间：{job.deadline || "未标注"}</p>
          <a className="button" href="/submit">信息纠错</a>
        </aside>
      </div>
    </article>
  );
}
