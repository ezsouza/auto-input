import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ExternalLink,
  Keyboard,
  MousePointer2,
  Square,
  X,
} from "lucide-react";
import "./studio.css";
import "./monitor.css";

const strings = {
  title: ["Monitor de execução", "Run monitor", "Monitor de ejecución"],
  activity: [
    "Atividade recente de mouse e teclado",
    "Recent mouse and keyboard activity",
    "Actividad reciente del ratón y del teclado",
  ],
  studio: ["Abrir Studio", "Open Studio", "Abrir Studio"],
  close: ["Fechar monitor", "Close monitor", "Cerrar monitor"],
  stop: ["Parar tudo", "Stop all", "Detener todo"],
  clicks: ["Cliques enviados", "Clicks sent", "Clics enviados"],
  rate: ["Cliques/s", "Clicks/s", "Clics/s"],
  batches: ["Lotes concluídos", "Batches finished", "Lotes completos"],
  sequences: ["Sequências", "Sequences", "Secuencias"],
  mouse: ["Mouse", "Mouse", "Ratón"],
  keyboard: ["Teclado", "Keyboard", "Teclado"],
  stopped: ["Parado", "Stopped", "Detenido"],
  running: ["Em execução", "Running", "En ejecución"],
  waiting_focus: [
    "Pausado · janela sem foco",
    "Paused · window unfocused",
    "En pausa · ventana sin foco",
  ],
  waiting_point: [
    "Aguardando posição",
    "Waiting for position",
    "Esperando posición",
  ],
  cursor_moved: [
    "Cursor fora da área",
    "Cursor outside area",
    "Cursor fuera del área",
  ],
  waiting_release: [
    "Aguardando soltar o botão",
    "Waiting for button release",
    "Esperando soltar el botón",
  ],
  batch_wait: ["Pausa entre lotes", "Between batches", "Pausa entre lotes"],
  target_missing: [
    "Parado · janela fechada",
    "Stopped · window closed",
    "Detenido · ventana cerrada",
  ],
  lock_interrupted: [
    "Parado · trava interrompida",
    "Stopped · cursor lock interrupted",
    "Detenido · bloqueo interrumpido",
  ],
  input_blocked: ["Entrada bloqueada", "Input blocked", "Entrada bloqueada"],
  send_failed: ["Falha no envio", "Input failed", "Error de envío"],
  offline: [
    "Sem conexão com o Studio",
    "Disconnected from Studio",
    "Sin conexión con Studio",
  ],
  connecting: ["Conectando", "Connecting", "Conectando"],
};

const binWidth = 6;

function trace(bins, baseline) {
  return bins
    .flatMap((count, i) => {
      if (!count) return [];
      const x = i * binWidth,
        h = Math.min(9, 4 + 2 * Math.log2(count));
      return [
        `M${x} ${baseline} q1 0 2 ${-h} l1.5 ${h * 1.55} Q${x + 5} ${baseline} ${x + binWidth} ${baseline}`,
      ];
    })
    .join(" ");
}

function ActivityPulse({ pulse, label }) {
  const traces = useRef(null);
  useLayoutEffect(() => {
    if (!pulse || (!pulse.mouse.some(Boolean) && !pulse.keyboard.some(Boolean)))
      return;
    const preference = matchMedia("(prefers-reduced-motion: reduce)");
    let scroll;
    function move() {
      scroll?.cancel();
      if (preference.matches) return;
      const offset = (-binWidth * pulse.phase) / pulse.step;
      scroll = traces.current.animate(
        [
          { transform: `translateX(${offset}px)` },
          { transform: `translateX(${offset - 5 * binWidth}px)` },
        ],
        { duration: 5 * pulse.step, fill: "forwards" },
      );
    }
    move();
    preference.addEventListener("change", move);
    return () => {
      scroll?.cancel();
      preference.removeEventListener("change", move);
    };
  }, [pulse]);
  const width = (pulse?.mouse.length ?? 48) * binWidth;
  return (
    <div className="activity-pulse" role="img" aria-label={label} title={label}>
      <div className="pulse-key" aria-hidden="true">
        <MousePointer2 size={12} />
        <Keyboard size={12} />
      </div>
      <svg
        viewBox={`0 0 ${width} 42`}
        preserveAspectRatio="none"
        aria-hidden="true"
      >
        <path
          className="pulse-baselines"
          d={`M0 11 H${width} M0 32 H${width}`}
        />
        <g ref={traces}>
          <path className="mouse-trace" d={trace(pulse?.mouse ?? [], 11)} />
          <path
            className="keyboard-trace"
            d={trace(pulse?.keyboard ?? [], 32)}
          />
        </g>
      </svg>
    </div>
  );
}

function RunMonitor() {
  const [data, setData] = useState(null),
    [offline, setOffline] = useState(false);
  useEffect(() => {
    let disposed = false,
      pending = false,
      timer;
    async function refresh() {
      if (pending || disposed) return;
      clearTimeout(timer);
      pending = true;
      try {
        if (window.pywebview?.api && !document.hidden) {
          const next = await window.pywebview.api.snapshot();
          if (!disposed) {
            setData(next);
            setOffline(false);
          }
        }
      } catch {
        if (!disposed) setOffline(true);
      } finally {
        pending = false;
        if (!disposed)
          timer = setTimeout(refresh, document.hidden ? 1400 : 250);
      }
    }
    refresh();
    document.addEventListener("visibilitychange", refresh);
    return () => {
      disposed = true;
      clearTimeout(timer);
      document.removeEventListener("visibilitychange", refresh);
    };
  }, []);
  const prefs = data?.preferences;
  useEffect(() => {
    const system = matchMedia("(prefers-color-scheme: dark)");
    const theme = () => {
      document.documentElement.dataset.theme =
        !prefs || prefs.theme === "system"
          ? system.matches
            ? "dark"
            : "light"
          : prefs.theme;
      document.documentElement.lang = prefs?.language || "pt-BR";
    };
    theme();
    system.addEventListener("change", theme);
    return () => system.removeEventListener("change", theme);
  }, [prefs?.theme, prefs?.language]);
  const lang = { "en-US": 1, "es-ES": 2 }[prefs?.language] ?? 0;
  const t = (key) => strings[key][lang];
  const call = async (method) => {
    try {
      await window.pywebview.api[method]();
    } catch {
      setOffline(true);
    }
  };
  return (
    <div className="run-monitor">
      <header>
        <div className="monitor-grip pywebview-drag-region">
          <Activity size={17} />
          <h1>{t("title")}</h1>
        </div>
        <button
          className="icon-btn"
          aria-label={t("studio")}
          title={t("studio")}
          onClick={() => call("open_studio")}
        >
          <ExternalLink size={16} />
        </button>
        <button
          className="icon-btn"
          aria-label={t("close")}
          title={t("close")}
          onClick={() => call("dismiss")}
        >
          <X size={17} />
        </button>
      </header>
      <div className="monitor-numbers">
        {["clicks", "rate", "batches", "sequences"].map((key) => (
          <div key={key}>
            <strong>
              {data && !offline
                ? data[key].toLocaleString(prefs.language)
                : "—"}
            </strong>
            <small>{t(key)}</small>
          </div>
        ))}
      </div>
      <ActivityPulse
        pulse={offline ? null : data?.pulse}
        label={t("activity")}
      />
      {["mouse", "keyboard"].map((channel) => {
        const item = data?.[channel];
        const state = offline ? "offline" : (item?.state ?? "connecting");
        const Icon = channel === "mouse" ? MousePointer2 : Keyboard;
        return (
          <div className="monitor-channel" key={channel} data-state={state}>
            <Icon size={15} />
            <div>
              <strong>{t(channel)}</strong>
              {item?.target && <small title={item.target}>{item.target}</small>}
            </div>
            <span role="status">{t(state)}</span>
          </div>
        );
      })}
      <footer>
        <button
          className="btn"
          disabled={offline || !(data?.mouse.armed || data?.keyboard.armed)}
          onClick={() => call("stop_all")}
        >
          <Square size={12} />
          {t("stop")} <kbd>F9</kbd>
        </button>
      </footer>
    </div>
  );
}
createRoot(document.getElementById("root")).render(<RunMonitor />);
