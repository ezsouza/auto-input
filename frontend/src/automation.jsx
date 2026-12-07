import React, { useState } from "react";
import {
  Activity,
  AudioWaveform,
  ChevronRight,
  Clock3,
  Crosshair,
  Grid2X2,
  Hash,
  Keyboard,
  Layers,
  Monitor,
  Mouse,
  Plus,
  SlidersHorizontal,
  Trash2,
  Zap,
} from "lucide-react";
import { Button, Dropdown, NumberField, Panel, Toggle } from "./ui";

export const mouseDefaults = {
  target: null,
  areas: [],
  lock_cursor: false,
  mode: "continuous",
  total_count: "10",
  interval: 1,
  button: "left",
  click_type: "single",
  repeat: "0",
  repeat_batches: false,
  batch_pause: "10",
};
export const keyDefaults = {
  target: null,
  interval: 0.1,
  use_custom_press: false,
  press_duration: 1,
  repeat: "0",
  keys: [],
};
export function keyName(k) {
  return typeof k === "string"
    ? k.replace(/^Key\./, "")
    : (k?.char ?? `VK ${k?.vk ?? "?"}`);
}

export function MouseSettings({ row, set, t }) {
  const modes = [
    [
      "continuous",
      Zap,
      t("Contínuo", "Continuous"),
      t("100 ms fixos · até parar", "Fixed 100 ms · until stopped"),
    ],
    [
      "total",
      Hash,
      t("Quantidade", "Count"),
      t("100 ms fixos · total definido", "Fixed 100 ms · set total"),
    ],
    [
      "custom",
      SlidersHorizontal,
      t("Personalizado", "Custom"),
      t("Escolha o intervalo fixo", "Set a fixed interval"),
    ],
  ];
  const buttons = [
    ["left", t("Esquerdo", "Left")],
    ["right", t("Direito", "Right")],
    ["middle", t("Central", "Middle")],
  ];
  return (
    <Panel
      icon={SlidersHorizontal}
      title={t("Configuração de cliques", "Click settings")}
    >
      <div className="field-title">{t("Modo de execução", "Run mode")}</div>
      <div
        className="modes"
        role="group"
        aria-label={t("Modo de execução", "Run mode")}
      >
        {modes.map(([id, Icon, title, sub]) => (
          <button
            key={id}
            aria-pressed={row.mode === id}
            className={"mode " + (row.mode === id ? "selected" : "")}
            onClick={() => set({ mode: id })}
          >
            <span className="mode-top">
              <Icon size={20} />
              <i className="radio-dot" />
            </span>
            <strong>{title}</strong>
            <small>{sub}</small>
          </button>
        ))}
      </div>
      <div className="fields">
        <div className="field">
          <span>{t("Botão do mouse", "Mouse button")}</span>
          <Dropdown
            label={t("Botão do mouse", "Mouse button")}
            value={row.button}
            options={buttons}
            onChange={(button) => set({ button })}
          />
        </div>
        {row.mode === "total" && (
          <NumberField
            label={t("Total de cliques", "Total clicks")}
            min={1}
            value={row.total_count}
            onChange={(total_count) => set({ total_count })}
          />
        )}
        {row.mode === "custom" && (
          <div className="field">
            <span>{t("Tipo de clique", "Click type")}</span>
            <Dropdown
              label={t("Tipo de clique", "Click type")}
              value={row.click_type}
              options={[
                ["single", t("Simples", "Single")],
                ["double", t("Duplo", "Double")],
              ]}
              onChange={(click_type) => set({ click_type })}
            />
          </div>
        )}
      </div>
      {row.mode === "custom" && (
        <>
          <div className="fields">
            <NumberField
              label={t(
                "Intervalo fixo entre ações",
                "Fixed interval between actions",
              )}
              min={0.01}
              max={5}
              step={0.01}
              unit="s"
              value={row.interval}
              onChange={(interval) => set({ interval })}
            />
            <NumberField
              label={
                row.repeat_batches
                  ? t("Cliques por lote", "Clicks per batch")
                  : t("Cliques (0 = contínuo)", "Clicks (0 = continuous)")
              }
              min={row.repeat_batches ? 1 : 0}
              value={row.repeat}
              onChange={(repeat) => set({ repeat })}
            />
          </div>
          <Toggle
            checked={row.repeat_batches}
            onChange={(repeat_batches) => set({ repeat_batches })}
          >
            {t("Repetir lote até parar", "Repeat batch until stopped")}
          </Toggle>
          {row.repeat_batches && (
            <NumberField
              label={t("Pausa entre lotes", "Pause between batches")}
              min={0.001}
              step="any"
              unit="s"
              value={row.batch_pause}
              onChange={(batch_pause) => set({ batch_pause })}
            />
          )}
        </>
      )}
    </Panel>
  );
}
export function KeyboardSettings({ row, set, t, capturing, capture }) {
  return (
    <Panel icon={Keyboard} title={t("Sequência de teclas", "Key sequence")}>
      <div className="keys">
        {row.keys.length ? (
          row.keys.map((key, i) => (
            <button
              type="button"
              className="key"
              key={i}
              title={t("Remover tecla", "Remove key")}
              onClick={() => set({ keys: row.keys.filter((_, n) => n !== i) })}
            >
              {keyName(key)}
            </button>
          ))
        ) : (
          <span>{t("Nenhuma tecla adicionada", "No keys added")}</span>
        )}
      </div>
      <Button icon={Plus} onClick={() => capture(!capturing)}>
        {capturing
          ? t("Pressione uma tecla…", "Press a key…")
          : t("Capturar tecla", "Capture key")}
      </Button>
      <div className="fields">
        <NumberField
          label={t("Intervalo entre teclas", "Key interval")}
          min={0.01}
          max={5}
          step={0.01}
          unit="s"
          value={row.interval}
          onChange={(interval) => set({ interval })}
        />
        <NumberField
          label={t("Repetições (0 = contínuo)", "Repeats (0 = continuous)")}
          value={row.repeat}
          onChange={(repeat) => set({ repeat })}
        />
      </div>
      <Toggle
        checked={row.use_custom_press}
        onChange={(use_custom_press) => set({ use_custom_press })}
      >
        {t("Segurar tecla", "Hold key")}
      </Toggle>
      {row.use_custom_press && (
        <NumberField
          label={t("Duração", "Hold duration")}
          min={0.1}
          max={10}
          step={0.1}
          unit="s"
          value={row.press_duration}
          onChange={(press_duration) => set({ press_duration })}
        />
      )}
    </Panel>
  );
}
function iconBackdrop(image) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 32;
  const context = canvas.getContext("2d");
  if (!context) return undefined;
  context.drawImage(image, 0, 0, 32, 32);
  const { data } = context.getImageData(0, 0, 32, 32);
  let light = 0,
    dark = 0,
    visible = 0;
  // Transparent padding should not outweigh a thin glyph such as ChatGPT's.
  for (let i = 0; i < data.length; i += 4) {
    const alpha = data[i + 3] / 255;
    const brightness =
      0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2];
    if (brightness >= 150) light += alpha;
    if (brightness <= 110) dark += alpha;
    visible += alpha;
  }
  if (light > visible * 0.55) return "dark";
  if (dark > visible * 0.55) return "light";
  return undefined;
}

function WindowArtwork({ src }) {
  const [backdrop, setBackdrop] = useState();
  return (
    <span className="target-icon" data-backdrop={backdrop} aria-hidden="true">
      <img
        src={src}
        alt=""
        width="26"
        height="26"
        onLoad={(event) => setBackdrop(iconBackdrop(event.currentTarget))}
      />
    </span>
  );
}

export function WindowIcon({ target }) {
  if (target?.icon)
    return <WindowArtwork key={target.icon} src={target.icon} />;
  return (
    <span className="target-icon" aria-hidden="true">
      <Monitor size={21} />
    </span>
  );
}

export function Destination({ row, choose, t }) {
  return (
    <Panel icon={Monitor} title={t("Destino", "Target")}>
      <button className="target" onClick={choose}>
        <WindowIcon target={row.target} />
        <span>
          <strong>
            {row.target?.title || t("Qualquer janela", "Any window")}
          </strong>
          <small>
            {row.target?.executable ||
              t("Usar a janela em primeiro plano", "Use the foreground window")}
          </small>
        </span>
        <ChevronRight size={17} />
      </button>
    </Panel>
  );
}
export function AreaPanel({ row, set, t, pick }) {
  return (
    <Panel
      icon={Crosshair}
      title={t("Áreas de clique", "Click areas")}
      action={<span className="counter">{row.areas.length}</span>}
    >
      {row.areas.length > 0 && (
        <div className="area-map">
          <svg
            viewBox="0 0 200 72"
            preserveAspectRatio="none"
            role="img"
            aria-label={t("Mapa das áreas", "Area map")}
          >
            {row.areas.map(([l, y, r, b], i) => (
              <g key={i}>
                <rect
                  x={l * 200}
                  y={y * 72}
                  width={Math.max(1, (r - l) * 200)}
                  height={Math.max(1, (b - y) * 72)}
                />
                <circle cx={(l + r) * 100} cy={(y + b) * 36} r="2" />
              </g>
            ))}
          </svg>
        </div>
      )}
      <p className="support">
        {row.areas.length
          ? t(
              "Os centros são percorridos na ordem de marcação.",
              "Clicks cycle through the selected centers.",
            )
          : row.target
            ? t(
                "Sem áreas marcadas. Os cliques seguem o cursor.",
                "No areas marked. Clicks follow the cursor.",
              )
            : t(
                "Escolha uma janela de destino para marcar uma área.",
                "Choose a target window to mark an area.",
              )}
      </p>
      <div className="actions">
        <Button icon={Plus} disabled={!row.target} onClick={pick}>
          {t("Marcar área", "Mark area")}
        </Button>
        {row.areas.length > 0 && (
          <Button
            kind="quiet"
            icon={Trash2}
            onClick={() =>
              set({
                areas: row.areas.slice(0, -1),
                lock_cursor: row.areas.length > 1 && row.lock_cursor === true,
              })
            }
          >
            {t("Desfazer", "Undo")}
          </Button>
        )}
      </div>
      <label className="cursor-lock-option">
        <span>
          <strong>{t("Travar cursor na área", "Lock cursor to area")}</strong>
          <small>
            {t(
              "Durante a execução. F9 libera o mouse.",
              "During the run. F9 releases the mouse.",
            )}
          </small>
        </span>
        <input
          type="checkbox"
          role="switch"
          disabled={!row.target || !row.areas.length}
          checked={row.lock_cursor === true}
          onChange={(e) => set({ lock_cursor: e.target.checked })}
        />
      </label>
    </Panel>
  );
}
export function Rhythm({ channel, row, t, running }) {
  const mouse = channel === "mouse";
  const interval = Number(
    mouse && row.mode !== "custom"
      ? 0.1
      : String(row.interval).replace(",", "."),
  );
  const ms = Number.isFinite(interval) ? Math.round(interval * 1000) : 0;
  const total = mouse
    ? row.mode === "total"
      ? row.total_count
      : row.mode === "custom"
        ? row.repeat
        : 0
    : row.repeat;
  const ticks = Math.min(9, Number(total) > 0 ? Number(total) : 9);
  const span = Math.max(400, ms * 6),
    spacing = (ms / span) * 280;
  return (
    <section className={"instrument " + (running ? "live" : "")}>
      <div className="instrument-head">
        <Activity size={18} />
        <h2>{t("Prévia do ritmo", "Timing preview")}</h2>
      </div>
      <div className="wave">
        <svg
          viewBox="0 0 300 80"
          role="img"
          aria-label={t(
            "Diagrama do intervalo configurado",
            "Configured interval diagram",
          )}
        >
          <defs>
            <pattern
              id="grid"
              width="12"
              height="12"
              patternUnits="userSpaceOnUse"
            >
              <circle cx="1" cy="1" r=".8" fill="#536057" />
            </pattern>
            <clipPath id="chart">
              <rect width="300" height="80" />
            </clipPath>
          </defs>
          <rect width="300" height="80" fill="url(#grid)" />
          <g clipPath="url(#chart)">
            <path d="M0 59 H300" className="baseline" />
            {ms > 0 &&
              Array.from({ length: ticks }, (_, i) => (
                <path
                  key={i}
                  d={`M${8 + i * spacing} 59 v-35 h${Math.max(2, Math.min(11, spacing / 3))} v35`}
                  className="pulse"
                />
              ))}
          </g>
        </svg>
        <div className="axis">
          <span>0 ms</span>
          <span>{Math.round(span / 2)} ms</span>
          <span>{span} ms</span>
        </div>
      </div>
      <div className="metrics">
        <div>
          <span>{t("Intervalo", "Interval")}</span>
          <strong>
            {ms} <small>ms</small>
          </strong>
        </div>
        <div>
          <span>{t("Por execução", "Per run")}</span>
          <strong>
            {Number(total) > 0 ? total : "∞"}{" "}
            <small>
              {mouse ? t("cliques", "clicks") : t("ciclos", "cycles")}
            </small>
          </strong>
        </div>
      </div>
    </section>
  );
}
