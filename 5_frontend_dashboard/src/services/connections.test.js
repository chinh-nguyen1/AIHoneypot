const settings = ["API_BASE_URL", "DASHBOARD_URL", "SIMULATION_URL", "DECOY_URL", "ENVIRONMENT_LABEL"];
const original = Object.fromEntries(settings.map((name) => [name, process.env["REACT_APP_" + name]]));

beforeEach(() => {
  jest.resetModules();
  settings.forEach((name) => delete process.env["REACT_APP_" + name]);
});
afterAll(() => {
  for (const name of settings) {
    if (original[name] === undefined) delete process.env["REACT_APP_" + name];
    else process.env["REACT_APP_" + name] = original[name];
  }
});

test("local defaults keep API, simulation and decoy independent", () => {
  const config = require("./connections");
  expect(config.API_BASE_URL).toBe("http://localhost:8000");
  expect(config.SIMULATION_URL).toBe("http://localhost:8081/");
  expect(config.DECOY_URL).toBe("http://localhost:8083/");
});

test("changing the decoy domain does not redirect API traffic", () => {
  process.env.REACT_APP_DECOY_URL = "https://trap.example.test/";
  const config = require("./connections");
  expect(config.DECOY_URL).toBe("https://trap.example.test/");
  expect(config.API_BASE_URL).toBe("http://localhost:8000");
});

test("a configured dashboard URL is used when returning from simulation", () => {
  process.env.REACT_APP_DASHBOARD_URL = "https://soc.example.test/";
  expect(require("./connections").dashboardSection("events-demo"))
    .toBe("https://soc.example.test/#events-demo");
});

test("service links reject script URLs and credentials", () => {
  process.env.REACT_APP_DECOY_URL = "javascript:alert(1)";
  expect(() => require("./connections")).toThrow();
  jest.resetModules();
  process.env.REACT_APP_DECOY_URL = "https://user:secret@example.test";
  expect(() => require("./connections")).toThrow();
});
