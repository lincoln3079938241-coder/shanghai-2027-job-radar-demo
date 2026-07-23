import "./globals.css";
import Link from "next/link";

export const metadata = {
  title: "2027届秋招岗位雷达",
  description: "AI 产品经理作品集项目：公开招聘信息的采集、校验与结构化筛选。"
};

const nav = [
  ["首页", "/"],
  ["岗位库", "/jobs"],
  ["公司", "/companies"],
  ["今日变化", "/changes"],
  ["数据源", "/sources"],
  ["提交线索", "/submit"],
  ["管理", "/admin"],
  ["私人投递", "/private"]
];

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>
        <div className="shell">
          <header className="topbar">
            <Link className="brand" href="/">
              <strong>2027届秋招岗位雷达</strong>
              <span>AI 产品经理作品集项目 · 公开信息采集与规则筛选</span>
            </Link>
            <nav className="nav">
              {nav.map(([label, href]) => (
                <Link key={href} href={href}>
                  {label}
                </Link>
              ))}
            </nav>
          </header>
          <main className="main">{children}</main>
        </div>
      </body>
    </html>
  );
}
