import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowDownToLine,
  ExternalLink,
  Keyboard,
  MousePointer2,
  Pause,
  Pencil,
  Play,
  Square,
  X,
} from "lucide-react";
import { Button } from "./ui";
import "./studio.css";
import "./monitor.css";
import { errorText } from "./errors";

const strings = {
  title: ["Monitor de execução", "Run monitor", "Monitor de ejecución"],
  activity: [
    "Atividade recente de mouse e teclado",
    "Recent mouse and keyboard activity",
    "Actividad reciente del ratón y del teclado",
  ],
  studio: ["Abrir Studio", "Open Studio", "Abrir Studio"],
  close: ["Fechar monitor", "Close monitor", "Cerrar monitor"],
  requiredUpdate: ["Atualização obrigatória", "Required update", "Actualización obligatoria"],
  update: ["Atualizar", "Update", "Actualizar"],
  stop: ["Parar tudo", "Stop all", "Detener todo"],
  resume: ["Continuar", "Resume", "Continuar"],
  pauseRun: ["Pausar", "Pause", "Pausar"],
  restart: ["Iniciar novamente", "Start again", "Volver a iniciar"],
  configure: ["Configurar execução", "Configure run", "Configurar ejecución"],
  edit: ["Editar", "Edit", "Editar"],
  stopEdit: ["Parar e editar", "Stop and edit", "Detener y editar"],
  confirmLock: ["Travar cursor e iniciar? F9 libera o mouse.", "Lock cursor and start? F9 releases it.", "¿Bloquear el cursor e iniciar? F9 lo libera."],
  cancel: ["Cancelar", "Cancel", "Cancelar"],
  user_paused: ["Pausado por você", "Paused by you", "En pausa manual"],
  clicks: ["Cliques", "Clicks", "Clics"],
  rate: ["Cliques/s", "Clicks/s", "Clics/s"],
  batches: ["Lotes", "Batches", "Lotes"],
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
  studio_protected: ["Studio protegido", "Studio protected", "Studio protegido"],
  interval: ["Intervalo", "Interval", "Intervalo"],
  lastGap: ["Último intervalo", "Last gap", "Último intervalo"],
  lastPause: ["Última pausa", "Last pause", "Última pausa"],
  pause: ["Pausa", "Pause", "Pausa"],
  chart: ["Atividade", "Activity", "Actividad"],
  details: ["Detalhes", "Details", "Detalles"],
  graph: ["Gráfico", "Chart", "Gráfico"],
  recent: ["Últimos", "Last", "Últimos"],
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

function ActivityPulse({ pulse, channel, label }) {
  const traces = useRef(null);
  useLayoutEffect(() => {
    if (!pulse) return;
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
    <svg className="activity-pulse" role="img" aria-label={label}
      viewBox={`0 0 ${width} 22`} preserveAspectRatio="none">
      <path className="pulse-baseline" d={`M0 11 H${width}`} />
      <g ref={traces}>
        <path className="pause-trace" d={(pulse?.[channel + "Pauses"] ?? []).map((paused, i) =>
          paused ? `M${i * binWidth} 11h${binWidth - 1}` : "").join(" ")} />
        <path className="input-trace" d={trace(pulse?.[channel] ?? [], 11)} />
      </g>
    </svg>
  );
}

function RunMonitor() {
  const [data, setData] = useState(null),
    [offline, setOffline] = useState(false),
    [pending, setPending] = useState(false),
    [confirmLock, setConfirmLock] = useState(false),
    [details, setDetails] = useState(false),
    [error, setError] = useState("");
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
  const duration = (s) => s < 1
    ? Math.round(s * 1000).toLocaleString(prefs?.language) + " ms"
    : s.toLocaleString(prefs?.language, { maximumFractionDigits: 1 }) + " s";
  const call = async (method, ...args) => {
    if (pending) return;
    setPending(true);
    setError("");
    try {
      const next = await window.pywebview.api[method](...args);
      if (next?.pulse) setData(next);
    } catch (e) {
      setError(e?.message ?? "UNKNOWN");
    } finally { setPending(false); }
  };
  const armed = data?.mouse.armed || data?.keyboard.armed;
  const paused = [data?.mouse, data?.keyboard].some(item => item?.armed && item.state === "user_paused");
  return (
    <div className="run-monitor">
      <header>
        <div className="monitor-grip pywebview-drag-region">
          <Activity size={17} />
          <h1>{t("title")}</h1>
        </div>
        {data?.availableUpdate && !data.requiredUpdate && (
          <Button className="monitor-update" kind="quiet" icon={ArrowDownToLine}
            title={t("update") + " · " + data.availableUpdate}
            aria-label={t("update") + " · " + data.availableUpdate} onClick={() => call("open_studio")} />
        )}
        <button
          className="btn monitor-open"
          aria-label={t("studio")}
          title={t("studio")}
          onClick={() => call("open_studio")}
        >
          <ExternalLink size={16} />
          {t("studio")}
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
      <main className="monitor-body">
      <div className="monitor-numbers">
        {["clicks", "rate", "batches", "sequences"].map((key) => (
          <div key={key}>
            <strong title={data && !offline ? data[key].toLocaleString(prefs.language) : undefined}>
              {data && !offline
                ? data[key].toLocaleString(prefs.language, data[key] >= 100000 ? {notation: "compact"} : {})
                : "—"}
            </strong>
            <small>{t(key)}</small>
          </div>
        ))}
      </div>
      <figure className="pulse-panel">
        <figcaption>
          <strong>{t("chart")}</strong>
          <small>{t("recent")} {duration(data?.pulse ? data.pulse.step * data.pulse.mouse.length / 1000 : 4.8)}</small>
          <Button kind="quiet" aria-controls="pulse-lanes" aria-pressed={details}
            onClick={() => setDetails(value => !value)}>{t(details ? "graph" : "details")}</Button>
        </figcaption>
        <div id="pulse-lanes">
          {["mouse", "keyboard"].map(channel => {
            const item = data?.[channel];
            const state = offline ? "offline" : (item?.state ?? "connecting");
            const timing = offline ? null : item?.timing;
            const waiting = item?.armed && timing?.pausedFor != null;
            const gapLabel = timing?.lastGap != null ? "lastGap" : "interval";
            const gap = timing?.lastGap ?? timing?.interval;
            const wait = waiting ? duration(timing.pausedFor) +
              (state === "batch_wait" && timing.batchPause != null ? " / " + duration(timing.batchPause) : "") : null;
            const Icon = channel === "mouse" ? MousePointer2 : Keyboard;
            const editLabel = t(item?.armed ? "stopEdit" : "edit") + " · " + t(channel);
            const readoutLabel = wait ? t("pause") : t(gapLabel);
            const readout = wait ?? (gap != null ? duration(gap) : "—");
            return (
              <section className="pulse-lane" data-channel={channel} data-state={state} key={channel}>
                <div className="lane-heading">
                  <Icon size={14} aria-hidden="true"/>
                  <strong>{t(channel)}</strong>
                  <small className="lane-target" title={item?.target}>{item?.target}</small>
                  <span className="lane-state" role="status" title={t(state)}>{t(state)}</span>
                  <Button className="edit-channel" kind="quiet" icon={Pencil}
                    title={editLabel} aria-label={editLabel} disabled={pending || offline}
                    onClick={() => call("edit", channel)} />
                </div>
                {details ? <dl className="lane-details">
                  {[
                    [t("interval"), timing?.interval == null ? "—" : duration(timing.interval)],
                    [t("lastGap"), timing?.lastGap == null ? "—" : duration(timing.lastGap)],
                    [t(waiting ? "pause" : "lastPause"), wait ?? (timing?.lastPause == null ? "—" : duration(timing.lastPause))],
                  ].map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}
                </dl> : <div className="lane-plot">
                  <ActivityPulse pulse={offline ? null : data?.pulse} channel={channel} label={t("activity") + " · " + t(channel)} />
                  <span className="plot-value" title={readoutLabel + " · " + readout}>
                    {gap != null || wait ? <small>{readoutLabel}</small> : null} {readout}
                  </span>
                </div>}
              </section>
            );
          })}
        </div>
      </figure>
      </main>
      <footer>
        {error && <small role="alert">{errorText(error, (...labels) => labels[lang])}</small>}
        {confirmLock && !armed && !data?.requiredUpdate && <small>{t("confirmLock")}</small>}
        <div className="monitor-actions">
        {data?.requiredUpdate ? <button className="btn" onClick={() => call("open_studio")}>
          {t("requiredUpdate")} · {data.requiredUpdate}</button>
        : armed ? <>
          <button className="btn" disabled={pending || offline} onClick={() => call("stop_all")}>
            <Square size={12}/>{t("stop")}</button>
          <button className="btn primary" disabled={pending || offline} onClick={() => call(paused ? "resume_all" : "pause_all")}>
            {paused ? <Play size={12}/> : <Pause size={12}/>}
            {t(paused ? "resume" : "pauseRun")} <kbd>{paused ? "F8" : "F9"}</kbd></button>
        </> : confirmLock ? <>
          <button className="btn" onClick={() => setConfirmLock(false)}>{t("cancel")}</button>
          <button className="btn primary" disabled={pending || offline} onClick={() => { setConfirmLock(false); call("restart", true); }}>{t("restart")}</button>
        </> : <button className="btn primary" disabled={pending || offline || !data}
          onClick={() => data.canRestart ? data.restartLocksCursor ? setConfirmLock(true) : call("restart") : call("open_studio")}>
          <Play size={12}/>{t(data?.canRestart ? "restart" : "configure")}</button>}
        </div>
      </footer>
    </div>
  );
}
createRoot(document.getElementById("root")).render(<RunMonitor />);
