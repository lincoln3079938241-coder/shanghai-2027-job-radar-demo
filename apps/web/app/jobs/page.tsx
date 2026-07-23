import Link from "next/link";
import { apiGet, Job } from "../../lib/api";

export const dynamic = "force-dynamic";

export default async function JobsPage({ searchParams }: { searchParams: { search?: string; sort?: string } }) {
  const qs = new URLSearchParams();
  if (searchParams.search) qs.set("search", searchParams.search);
  if (searchParams.sort) qs.set("sort", searchParams.sort);
  qs.set("limit", "50");
  const jobs = await apiGet<Job[]>(`/api/jobs?${qs.toString()}`, []);
  return (
    <div>
      <div className="section-title">
        <h1>岗位库</h1>
      </div>
      <form className="toolbar">
        <input name="search" placeholder="搜索公司、职位、JD" defaultValue={searchParams.search || ""} />
        <select name="sort" defaultValue={searchParams.sort || "latest"}>
          <option value="latest">最新发现</option>
          <option value="deadline">最早截止</option>
          <option value="match">匹配度</option>
          <option value="trust">可信度</option>
          <option value="company">公司名称</option>
        </select>
        <button className="button" type="submit">筛选</button>
      </form>
      <table className="table">
        <thead>
          <tr>
            <th>公司</th>
            <th>岗位</th>
            <th>类别</th>
            <th>地点</th>
            <th>验证</th>
            <th>截止</th>
            <th>匹配</th>
          </tr>
        </thead>
        <tbody>
          {jobs.map((job) => (
            <tr key={job.id}>
              <td>{job.company?.company_name_cn}</td>
              <td><Link href={`/jobs/${job.id}`}>{job.job_title}</Link></td>
              <td>{job.job_category}</td>
              <td>{job.locations_raw}</td>
              <td><span className="tag">{job.verification_status}</span></td>
              <td>{job.deadline || "未标注"}</td>
              <td>{job.match_score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
