import Link from "next/link";
import { apiGet, Job, Source } from "../lib/api";

export const dynamic = "force-dynamic";

type Stats = {
  today_new_companies: number;
  today_new_shanghai_jobs: number;
  official_confirmed_jobs: number;
  pending_submissions: number;
  last_updated_at?: string;
  configured_company_records: number;
  source_checks_24h: number;
  source_check_failures_24h: number;
};

export default async function HomePage() {
  const stats = await apiGet<Stats>("/api/stats", {
    today_new_companies: 0,
    today_new_shanghai_jobs: 0,
    official_confirmed_jobs: 0,
    pending_submissions: 0,
    configured_company_records: 0,
    source_checks_24h: 0,
    source_check_failures_24h: 0
  });
  const jobs = await apiGet<Job[]>("/api/jobs?limit=8&sort=match", []);
  const sources = await apiGet<Source[]>("/api/sources/status?limit=6", []);

  return (
    <div className="grid">
      <section className="card">
        <div className="muted">AI 产品经理作品集项目 · 公开 Demo</div>
        <h1>2027届秋招岗位雷达</h1>
        <p>面向2027届校招生的公开岗位智能监测与筛选工具，通过多源信息采集、规则校验和结构化筛选，降低重复搜索和岗位遗漏。</p>
        <p className="muted">默认展示脱敏样例，不代表任何企业当前有岗或项目已覆盖该企业。</p>
      </section>
      <section className="grid stats">
        <Metric label="今日新增招聘公司" value={stats.today_new_companies} />
        <Metric label="今日新增上海岗位" value={stats.today_new_shanghai_jobs} />
        <Metric label="官网确认岗位" value={stats.official_confirmed_jobs} />
        <Metric label="待验证线索" value={stats.pending_submissions} />
      </section>

      <section className="grid stats">
        <Metric label="配置记录（含样例）" value={stats.configured_company_records} />
        <Metric label="24小时来源检查" value={stats.source_checks_24h} />
        <Metric label="24小时异常检查" value={stats.source_check_failures_24h} />
        <Metric label="最近更新" value={stats.last_updated_at ? new Date(stats.last_updated_at).toLocaleString("zh-CN") : "暂无"} />
      </section>

      <section className="grid two">
        <div className="card">
          <div className="section-title">
            <h2>今日优先岗位</h2>
            <Link className="button" href="/jobs">
              查看岗位库
            </Link>
          </div>
          <JobTable jobs={jobs} />
        </div>
        <div className="card">
          <div className="section-title">
            <h2>数据源运行状态</h2>
            <Link className="button" href="/sources">
              全部来源
            </Link>
          </div>
          <ul>
            {sources.map((source) => (
              <li key={source.id}>
                {source.source_name} <span className={source.last_error ? "tag amber" : "tag green"}>{source.last_error ? "需检查" : "正常/未启用"}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>
      <section className="card muted">
        本项目仅聚合公开招聘信息，用于个人学习与求职信息管理。岗位状态和要求以企业官方招聘页面为准。
      </section>
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="card">
      <div className="muted">{label}</div>
      <div className="metric">{value}</div>
    </div>
  );
}

function JobTable({ jobs }: { jobs: Job[] }) {
  return (
    <table className="table">
      <thead>
        <tr>
          <th>公司</th>
          <th>岗位</th>
          <th>地点</th>
          <th>匹配</th>
        </tr>
      </thead>
      <tbody>
        {jobs.map((job) => (
          <tr key={job.id}>
            <td>{job.company?.company_name_cn}</td>
            <td>
              <Link href={`/jobs/${job.id}`}>{job.job_title}</Link>
              {job.is_demo ? <span className="tag amber">DEMO</span> : null}
            </td>
            <td>{job.locations_raw}</td>
            <td>{job.match_score}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
