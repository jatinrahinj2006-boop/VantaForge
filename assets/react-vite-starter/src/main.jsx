import React from "react";
import { createRoot } from "react-dom/client";
import { ArrowRight, BarChart3, CheckCircle2, Command, Layers3, Search } from "lucide-react";
import "./styles.css";

const metrics = [
  { label: "Research signals", value: "42", tone: "teal" },
  { label: "UI states mapped", value: "18", tone: "gold" },
  { label: "Design risks fixed", value: "9", tone: "rose" },
];

const tasks = [
  "Reference scan complete",
  "First viewport direction locked",
  "Responsive audit queued",
  "Interaction states reviewed",
];

function App() {
  return (
    <main className="shell">
      <aside className="rail" aria-label="Workspace navigation">
        <div className="mark"><Command size={18} /></div>
        <button className="railButton active" aria-label="Overview"><Layers3 size={18} /></button>
        <button className="railButton" aria-label="Research"><Search size={18} /></button>
        <button className="railButton" aria-label="Metrics"><BarChart3 size={18} /></button>
      </aside>

      <section className="workspace">
        <nav className="topbar">
          <div>
            <p className="eyebrow">VantaForge</p>
            <h1>Design the product surface before the landing page.</h1>
          </div>
          <button className="primaryButton">
            Start build <ArrowRight size={16} />
          </button>
        </nav>

        <section className="heroGrid">
          <div className="briefPanel">
            <p className="sectionLabel">Direction</p>
            <h2>Research-led interface system for a focused product team.</h2>
            <p>
              Replace this copy with the user's specific product promise, workflow, audience, and
              trust signals. Keep the first viewport inspectable and useful.
            </p>
            <div className="briefActions">
              <button className="darkButton">View UI brief</button>
              <button className="ghostButton">Run audit</button>
            </div>
          </div>

          <div className="productSurface" aria-label="Product preview">
            <div className="surfaceHeader">
              <span>Live design board</span>
              <strong>v0.1</strong>
            </div>
            <div className="metricsGrid">
              {metrics.map((metric) => (
                <article className={`metric ${metric.tone}`} key={metric.label}>
                  <span>{metric.label}</span>
                  <strong>{metric.value}</strong>
                </article>
              ))}
            </div>
            <div className="taskList">
              {tasks.map((task) => (
                <div className="task" key={task}>
                  <CheckCircle2 size={17} />
                  <span>{task}</span>
                </div>
              ))}
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
