import { getEventGuidance } from "./eventGuidance";

test("provides case-specific remediation for every supported attack type", () => {
  const titles = {
    SQLi: "Tham số hóa truy vấn",
    XSS: "Mã hóa đầu ra theo ngữ cảnh",
    CmdI: "Loại bỏ việc gọi shell",
    PathTraversal: "Ràng buộc đường dẫn vào thư mục cho phép",
  };
  for (const [attack_type, title] of Object.entries(titles)) {
    const steps = getEventGuidance({ classification_status: "CLASSIFIED", attack_type });
    expect(steps).toHaveLength(3);
    expect(steps[0][0]).toBe(title);
  }
});

test("uses verification for unknown or unclassified labels and two steps for normal traffic", () => {
  const unknown = getEventGuidance({ classification_status: "CLASSIFIED", attack_type: "constructor" });
  const unclassified = getEventGuidance({ classification_status: "UNCLASSIFIED", attack_type: "SQLi" });
  expect(unknown).toEqual(unclassified);
  expect(unclassified[0][0]).toBe("Đối chiếu nhật ký");
  expect(getEventGuidance({ classification_status: "CLASSIFIED", attack_type: "Normal" })).toHaveLength(2);
});
