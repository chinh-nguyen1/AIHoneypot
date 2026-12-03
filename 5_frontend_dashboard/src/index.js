import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import DemoConsole from "./components/DemoConsole";

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(
  <React.StrictMode>
    {window.location.port === "8081" || new URLSearchParams(window.location.search).get("view") === "simulation" ? <DemoConsole /> : <App />}
  </React.StrictMode>,
);
