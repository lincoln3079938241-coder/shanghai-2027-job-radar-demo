import { apiGet } from "../../lib/api";

export const dynamic = "force-dynamic";

type Change = { id: number; job_id: number; change_type: string; old_value?: string; new_value?: string; detected_at: string };

export default async function ChangesPage() {
  const changes = await apiGet<Change[]>("/api/changes?limit=100", []);
  return (
    <div>
      <div className="section-title"><h1>今日变化</h1></div>
      <table className="table">
        <thead><tr><th>时间</th><th>岗位ID</th><th>类型</th><th>旧值</th><th>新值</th></tr></thead>
        <tbody>
          {changes.map((change) => (
            <tr key={change.id}>
              <td>{new Date(change.detected_at).toLocaleString("zh-CN")}</td>
              <td>{change.job_id}</td>
              <td>{change.change_type}</td>
              <td>{change.old_value || "-"}</td>
              <td>{change.new_value || "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
