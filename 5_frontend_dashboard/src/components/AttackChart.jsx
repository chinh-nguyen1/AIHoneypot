import { translate as t, useI18n } from "../i18n";
import React from "react";
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from "chart.js";
import { Bar } from "react-chartjs-2";
ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);
const classificationColors = {
  Normal: "#82ddbc",
  SQLi: "#f18b8b",
  XSS: "#f2ba77",
  CmdI: "#c8a4f4",
  PathTraversal: "#8cb9ef"
};
export function createAttackChartData(stats) {
  const attackCounts = stats.attack_counts;
  const labels = Object.keys(attackCounts);
  const colors = labels.map(label => classificationColors[label] ?? "#a4b2c8");
  return {
    labels,
    datasets: [{
      label: t("Số sự kiện theo nhãn phân loại"),
      data: labels.map(label => attackCounts[label]),
      backgroundColor: colors,
      borderColor: colors,
      borderRadius: 5,
      maxBarThickness: 56
    }]
  };
}
function StatusMessage({
  children,
  error = false
}) {
  useI18n();
  return <p role={error ? "alert" : "status"} style={{
    color: error ? "#ff8a80" : "#aaa"
  }}>
      {children}
    </p>;
}
export default function AttackChart({
  stats,
  loading,
  refreshing,
  error,
  title = t("Phân loại sự kiện")
}) {
  useI18n();
  const chartData = stats && stats.attack_counts ? createAttackChartData(stats) : null;
  const hasClassifications = chartData?.labels.length > 0;
  const options = {
    responsive: true,
    plugins: {
      legend: {
        display: false
      }
    },
    scales: {
      x: {
        ticks: {
          color: "#cccccc"
        },
        grid: {
          color: "#333344"
        }
      },
      y: {
        beginAtZero: true,
        ticks: {
          color: "#cccccc",
          precision: 0
        },
        grid: {
          color: "#263348"
        }
      }
    }
  };
  return <div className="soc-panel">
      <h2>{t(title)}</h2>
      {error && <StatusMessage error>{t("Không thể cập nhật biểu đồ: ")}{t(error)}
          {stats && t(" Đang hiển thị dữ liệu lần tải thành công trước đó.")}
        </StatusMessage>}
      {!error && loading && <StatusMessage>{t("Đang tải dữ liệu biểu đồ...")}</StatusMessage>}
      {!error && refreshing && <StatusMessage>{t("Đang cập nhật dữ liệu biểu đồ...")}</StatusMessage>}
      {!stats && error ? null : !stats || loading ? null : !chartData ? <StatusMessage error>{t("API thống kê không có dữ liệu phân loại hợp lệ.")}</StatusMessage> : !hasClassifications ? <StatusMessage>{t("Chưa có sự kiện được phân loại để hiển thị.")}</StatusMessage> : <Bar options={options} data={chartData} />}
    </div>;
}
