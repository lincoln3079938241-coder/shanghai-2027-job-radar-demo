import { apiGet, Source } from "../../lib/api";

export const dynamic = "force-dynamic";

export default async function SourcesPage() {
  const sources = await apiGet<Source[]>("/api/sources/status?limit=100", []);
  return (
    <div>
      <div className="section-title"><h1>数据源状态</h1></div>
      <table className="table">
        <thead><tr><th>来源</th><th>类型</th><th>可信等级</th><th>最近检查</th><th>最近成功</th><th>错误摘要</th><th>启用</th></tr></thead>
        <tbody>
          {sources.map((source) => (
            <tr key={source.id}>
              <td>{source.source_name}</td>
              <td>{source.source_type}</td>
              <td>{source.official_level}</td>
              <td>{source.last_checked_at || "尚未检查"}</td>
              <td>{source.last_success_at || "尚未成功"}</td>
              <td>{source.last_error || "-"}</td>
              <td>{source.enabled ? "是" : "否"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
