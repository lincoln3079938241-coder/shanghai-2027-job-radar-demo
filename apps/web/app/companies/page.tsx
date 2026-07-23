import { apiGet, Company } from "../../lib/api";

export const dynamic = "force-dynamic";

export default async function CompaniesPage() {
  const companies = await apiGet<Company[]>("/api/companies?limit=100", []);
  return (
    <div>
      <div className="section-title"><h1>公司页面</h1></div>
      <table className="table">
        <thead><tr><th>公司</th><th>行业</th><th>类型</th><th>上海业务</th><th>状态</th><th>招聘官网</th><th>最近检查</th></tr></thead>
        <tbody>
          {companies.map((company) => (
            <tr key={company.id}>
              <td>{company.company_name_cn}</td>
              <td>{company.industry}</td>
              <td>{company.company_type}</td>
              <td>{company.has_shanghai_office ? "是" : "待确认"}</td>
              <td><span className="tag amber">{company.monitoring_status}</span></td>
              <td>{company.campus_url ? <a href={company.campus_url} target="_blank" rel="noreferrer">打开</a> : "未配置"}</td>
              <td>{company.last_checked_at || "尚未检查"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
