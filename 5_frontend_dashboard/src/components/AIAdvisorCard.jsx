import React from "react";

export default function AIAdvisorCard({ recommendation }) {
  const hasRecommendation =
    typeof recommendation === "string" && recommendation.trim().length > 0;

  return (
    <div className="soc-panel">
      <h2>Khuyến nghị AI</h2>
      <p style={{ margin: 0, fontSize: "14px", lineHeight: "1.5" }}>
        {hasRecommendation
          ? recommendation
          : "Chưa có khuyến nghị từ response API hiện tại."}
      </p>
    </div>
  );
}
