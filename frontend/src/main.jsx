import React, { useCallback, useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  ArrowUpFromLine,
  BookOpen,
  Check,
  ChevronRight,
  CircleHelp,
  Command,
  Crosshair,
  FileJson,
  Folder,
  FolderOpen,
  Info,
  Keyboard,
  Layers,
  Maximize,
  Monitor,
  Moon,
  MousePointer2,
  Play,
  Plus,
  PanelLeftClose,
  PanelLeftOpen,
  PictureInPicture2,
  Pencil,
  RefreshCw,
  TextCursorInput,
  Trash2,
  Save,
  Search,
  Settings2,
  Square,
  Sun,
  X,
} from "lucide-react";
import { Button, ChoiceGroup, Dropdown, Modal, Panel } from "./ui";
import brazil from "flag-icons/flags/4x3/br.svg";
import usa from "flag-icons/flags/4x3/us.svg";
import spain from "flag-icons/flags/4x3/es.svg";
import studioMark from "./studio-mark.svg";
import spanish from "./es.json";
import { errorText } from "./errors";
import {
  AreaPanel,
  Destination,
  KeyboardSettings,
  MouseSettings,
  Rhythm,
  WindowIcon,
  mouseDefaults,
  keyDefaults,
} from "./automation";
import "./studio.css";
import { StudioScene, usePageMotion } from "./StudioScene";

const compactViewport = matchMedia("(max-width: 880px), (max-height: 550px)");

const api = () => window.pywebview.api;
const initialRun = {
  mouse: false,
  keyboard: false,
  epoch: 0,
  capture: false,
  status: "idle",
};
function App() {
  const [page, go] = useState("mouse"),
    [boot, setBoot] = useState(null),
    [prefs, setPrefs] = useState({ language: "pt-BR", theme: "system" });
  const [config, configure] = useState({
      mouse: mouseDefaults,
      keyboard: keyDefaults,
    }),
    [run, setRun] = useState(initialRun);
  const [profiles, listProfiles] = useState([]),
    [profile, setProfile] = useState({ mouse: "", keyboard: "" }),
    [modified, mark] = useState({ mouse: false, keyboard: false });
  const loadedRevisions = useRef({});
  const [scope, setScope] = useState("both"),
    [filter, setFilter] = useState("all");
  const [smallWindow, setSmallWindow] = useState(compactViewport.matches);
  const [railPreference, setRailPreference] = useState({});
  const railSize = smallWindow ? "small" : "large";
  const compact = railPreference[railSize] ?? smallWindow;
  useEffect(() => {
    const resize = (event) => setSmallWindow(event.matches);
    compactViewport.addEventListener("change", resize);
    return () => compactViewport.removeEventListener("change", resize);
  }, []);
  const [editing, setEditing] = useState(null),
    [selected, selectProfile] = useState(null);
  const editingRef = useRef(null);
  const mainRef = usePageMotion(page, Boolean(editing));
  const [pair, setPair] = useState({ mouse: "", keyboard: "" });
  const pendingPair = useRef(null);
  const [focusSettings, setFocusSettings] = useState(false);
  const settingsPanel = useRef(null);
  const [dialog, show] = useState(null),
    [name, setName] = useState(""),
    [confirm, setConfirm] = useState(false),
    [query, search] = useState("");
  const [windows, listWindows] = useState([]),
    [loadingWindows, scanning] = useState(false),
    [picking, setPicking] = useState(false);
  const [error, setError] = useState(""),
    [notice, notify] = useState(""),
    [checkState, setCheckState] = useState(""),
    [busy, lock] = useState(false);
  const epoch = useRef(0),
    pending = useRef(false);
  const release = run.release;
  const t = (pt, en, es) =>
    prefs.language === "es-ES"
      ? (es ?? spanish[en] ?? en)
      : prefs.language === "en-US"
        ? en
        : pt;
  const report = useCallback((e) => setError(e?.message || String(e)), []);
  const status = useCallback((s) => {
    if (!s || s.epoch < epoch.current) return;
    epoch.current = s.epoch;
    setRun(s);
    if (s.key != null) {
      if (editingRef.current) {
        setEditing((e) =>
          e && e.draft.keyboard
            ? {
                ...e,
                draft: {
                  ...e.draft,
                  keyboard: {
                    ...e.draft.keyboard,
                    keys: [...e.draft.keyboard.keys, s.key],
                  },
                },
              }
            : e,
        );
        return;
      }
      configure((c) => ({
        ...c,
        keyboard: { ...c.keyboard, keys: [...c.keyboard.keys, s.key] },
      }));
      mark((previous) => ({ ...previous, keyboard: true }));
    }
  }, []);
  useEffect(() => {
    let disposed = false,
      starting = false,
      timer;
    async function init() {
      if (starting || !window.pywebview?.api) return;
      starting = true;
      try {
        const info = await api().boot();
        if (disposed) return;
        setBoot(info);
        setPrefs(info.preferences);
        epoch.current = info.epoch;
        listProfiles(info.profiles);
        configure({
          mouse: { ...mouseDefaults, target: info.target },
          keyboard: { ...keyDefaults, target: info.target },
        });
        const poll = async () => {
          try {
            const s = await api().status();
            if (!disposed) status(s);
          } catch (e) {
            if (!disposed) report(e);
          } finally {
            if (!disposed) timer = setTimeout(poll, 180);
          }
        };
        poll();
      } catch (e) {
        report(e);
      }
    }
    window.addEventListener("pywebviewready", init);
    init();
    return () => {
      disposed = true;
      clearTimeout(timer);
      window.removeEventListener("pywebviewready", init);
    };
  }, [report, status]);
  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const update = () => {
      document.documentElement.dataset.theme =
        prefs.theme === "system"
          ? media.matches
            ? "dark"
            : "light"
          : prefs.theme;
    };
    update();
    document.documentElement.lang = prefs.language;
    if (prefs.theme === "system") {
      media.addEventListener("change", update);
      return () => media.removeEventListener("change", update);
    }
  }, [prefs]);
  useEffect(() => {
    if (!picking) return;
    const onKeyDown = (event) => {
      if (event.key === "Escape") {
        event.preventDefault();
        api().cancel_area().catch(report);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [picking, report]);
  useEffect(() => {
    if (!notice) return;
    const id = setTimeout(() => notify(""), 3200);
    return () => clearTimeout(id);
  }, [notice]);
  const titles = {
    mouse: t("Auto clique", "Auto click"),
    keyboard: t("Macro de teclado", "Keyboard macro"),
    profiles: t("Perfis", "Profiles"),
    settings: t("Preferências", "Preferences"),
    help: t("Guia de uso", "User guide"),
  };
  const auto = page === "mouse" || page === "keyboard",
    row = (editing?.draft ?? config)[page],
    active = run.mouse || run.keyboard;
  const change = (patch) => {
    if (editing) {
      setEditing((e) => ({
        ...e,
        draft: { ...e.draft, [page]: { ...e.draft[page], ...patch } },
      }));
      return;
    }
    configure((c) => ({ ...c, [page]: { ...c[page], ...patch } }));
    mark((previous) => ({ ...previous, [page]: true }));
  };
  useEffect(() => {
    const editFromMonitor = async ({ detail }) => {
      if (detail !== "mouse" && detail !== "keyboard") return;
      if (editingRef.current && !editingRef.current.draft[detail]) return;
      try { status(await api().status()); } catch (e) { report(e); }
      go(detail);
      setFocusSettings(true);
    };
    window.addEventListener("studio-edit", editFromMonitor);
    return () => window.removeEventListener("studio-edit", editFromMonitor);
  }, [status, report]);
  useEffect(() => {
    if (focusSettings && !busy && settingsPanel.current) {
      settingsPanel.current.focus({ preventScroll: true });
      settingsPanel.current.closest("main").scrollTo({ top: 0 });
      setFocusSettings(false);
    }
  }, [focusSettings, busy, page]);
  function assignProfile(data, label, catalog = profiles) {
    const channels = ["mouse", "keyboard"].filter((channel) => data[channel]);
    const revision = catalog.find(item => item.name === label)?.revision;
    for (const channel of channels) loadedRevisions.current[channel] = revision;
    setProfile((previous) => ({
      ...previous,
      ...Object.fromEntries(channels.map((channel) => [channel, label])),
    }));
    mark((previous) => ({
      ...previous,
      ...Object.fromEntries(channels.map((channel) => [channel, false])),
    }));
  }
  function navigate(dest) {
    if (run.capture) api().capture(false).catch(report);
    go(dest);
    setError("");
    notify("");
  }
  async function task(action) {
    if (pending.current) return;
    pending.current = true;
    lock(true);
    setError("");
    try {
      await action();
    } catch (e) {
      report(e);
      if (e?.message === "PROFILE_CHANGED")
        listProfiles(await api().profile_catalog());
    } finally {
      pending.current = false;
      lock(false);
    }
  }
  function editProfile(item) {
    task(async () => {
      const data = await api().inspect_profile(item.name);
      const draft = {};
      if (data.mouse)
        draft.mouse = { ...mouseDefaults, mode: "custom", ...data.mouse };
      if (data.keyboard) draft.keyboard = { ...keyDefaults, ...data.keyboard };
      editingRef.current = item;
      setEditing({ ...item, draft });
      go(data.mouse ? "mouse" : "keyboard");
      setFocusSettings(true);
    });
  }
  async function closeEditor() {
    if (run.capture) await api().capture(false);
    editingRef.current = null;
    setEditing(null);
    go("profiles");
  }
  function saveEdit() {
    task(async () => {
      const catalog = await api().update_profile(
        editing.name,
        editing.revision,
        editing.draft,
      );
      listProfiles(catalog);
      const refreshed = {};
      for (const channel of Object.keys(editing.draft)) {
        if (profile[channel] === editing.name && !modified[channel] &&
            loadedRevisions.current[channel] === editing.revision) {
          loadedRevisions.current[channel] = catalog.find(p => p.name === editing.name)?.revision;
          refreshed[channel] = editing.draft[channel];
        }
      }
      configure(previous => ({ ...previous, ...refreshed }));
      await closeEditor();
      notify(t("Perfil salvo", "Profile saved"));
    });
  }
  function manage(item, action) {
    setError("");
    selectProfile(item);
    setName(item.name);
    show(action);
  }
  function finishManagement() {
    task(async () => {
      const deleting = dialog === "delete";
      const replacement = deleting ? "" : name.trim();
      const result = deleting
        ? await api().delete_profile(selected.name, selected.revision)
        : await api().rename_profile(
            selected.name,
            selected.revision,
            replacement,
          );
      listProfiles(result);
      for (const channel of ["mouse", "keyboard"]) {
        if (profile[channel] === selected.name && loadedRevisions.current[channel] === selected.revision)
          loadedRevisions.current[channel] = result.find(p => p.name === replacement)?.revision;
      }
      setProfile((previous) =>
        Object.fromEntries(
          Object.entries(previous).map(([channel, value]) => [
            channel,
            value === selected.name ? replacement : value,
          ]),
        ),
      );
      show(null);
      notify(
        deleting
          ? t("Perfil excluído", "Profile deleted")
          : t("Perfil renomeado", "Profile renamed"),
      );
    });
  }
  async function apply(data, label) {
    if (!data) return;
    status(await api().status());
    configure((c) => ({
      mouse: data.mouse
        ? {
            ...mouseDefaults,
            target: c.mouse.target,
            mode: "custom",
            ...data.mouse,
          }
        : c.mouse,
      keyboard: data.keyboard
        ? { ...keyDefaults, target: c.keyboard.target, ...data.keyboard }
        : c.keyboard,
    }));
    assignProfile(data, label);
    go(data.mouse ? "mouse" : "keyboard");
    setFocusSettings(true);
    notify(t("Configuração carregada", "Configuration loaded"));
  }
  async function scan() {
    scanning(true);
    try {
      listWindows(await api().windows());
    } catch (e) {
      report(e);
    } finally {
      scanning(false);
    }
  }
  function openTarget() {
    search("");
    show("target");
    scan();
  }
  function saveDialog() {
    setScope(auto ? page : "both");
    setName("");
    setConfirm(false);
    show("save");
  }
  async function save() {
    await task(async () => {
      const clean = name.trim();
      if (!clean) return;
      const settings = scope === "both" ? config : { [scope]: config[scope] };
      const reply = await api().save_profile(clean, settings, confirm);
      if (reply.exists) {
        setConfirm(true);
        return;
      }
      listProfiles(reply.profiles);
      assignProfile(settings, clean, reply.profiles);
      show(null);
      notify(t("Perfil salvo", "Profile saved"));
    });
  }
  const changedChannels = ["mouse", "keyboard"].filter(channel =>
    profile[page] && profile[channel] === profile[page] && modified[channel]);
  function saveLoadedProfile() {
    task(async () => {
      const label = profile[page];
      const revision = loadedRevisions.current[page];
      if (!revision || changedChannels.some(channel => loadedRevisions.current[channel] !== revision))
        throw new Error("PROFILE_CHANGED");
      const settings = Object.fromEntries(changedChannels.map(channel => [channel, config[channel]]));
      const catalog = await api().update_profile(label, revision, settings, true);
      listProfiles(catalog);
      for (const channel of ["mouse", "keyboard"]) {
        if (profile[channel] === label && loadedRevisions.current[channel] === revision)
          loadedRevisions.current[channel] = catalog.find(item => item.name === label)?.revision;
      }
      assignProfile(settings, label, catalog);
      notify(t("Perfil atualizado", "Profile updated", "Perfil actualizado"));
    });
  }
  async function preference(patch) {
    const next = { ...prefs, ...patch };
    await task(async () => {
      await api().preferences(next.language, next.theme);
      setPrefs(next);
    });
  }
  async function selectArea() {
    setPicking(true);
    await task(async () => {
      const area = await api().pick_area(
        row.target,
        row.areas,
        t("Arraste para marcar. Esc cancela.", "Drag to mark. Esc cancels."),
        t("Cancelar (Esc)", "Cancel (Esc)"),
      );
      if (area) change({ areas: [...row.areas, area] });
    });
    setPicking(false);
  }
  function nav(id, Icon) {
    return (
      <button
        title={titles[id]}
        aria-label={titles[id]}
        aria-current={page === id ? "page" : undefined}
        className={"navitem " + (page === id ? "on" : "")}
        disabled={picking || (editing && !editing.draft[id])}
        onClick={() => navigate(id)}
      >
        <Icon size={18} />
        <span className="nav-caption">
          {titles[id]}
          {profile[id] && <small>{profile[id]}</small>}
          {run[id] && (
            <small
              className="nav-running"
              data-state={id === "mouse" ? run.status : run.keyboard_status}
            >
              <i className="led" />
              {message[id === "mouse" ? run.status : run.keyboard_status] ||
                message.running}
            </small>
          )}
        </span>
      </button>
    );
  }
  const message = {
    lock_interrupted: t(
      "Trava interrompida · verifique a janela",
      "Lock interrupted · check the window",
    ),
    running: t("Em execução", "Running"),
    target_missing: t("Janela fechada", "Window closed", "Ventana cerrada"),
    send_failed: t("Falha no envio", "Input failed", "Error de envío"),
    waiting_focus: t("Aguardando foco", "Waiting for focus"),
    studio_protected: t("Studio protegido", "Studio protected", "Studio protegido"),
    user_paused: t("Pausado por você", "Paused by you", "En pausa manual"),
    waiting_point: t("Aguardando posição", "Waiting for position"),
    waiting_release: t("Solte o botão do mouse", "Release the mouse button"),
    cursor_moved: t("Cursor fora da área", "Cursor outside area"),
    batch_wait: t("Pausa entre lotes", "Batch pause"),
    input_blocked: t(
      "Clique recusado pelo Windows",
      "Windows rejected the click",
    ),
  };
  const stateLabel =
    run.mouse && run.keyboard
      ? run.status === "running" && run.keyboard_status === "running"
        ? t("Mouse e teclado em execução", "Mouse and keyboard running")
        : run.status === run.keyboard_status
          ? message[run.status]
          : [run.status, run.keyboard_status].includes("running")
            ? t("Execução parcial", "Partially running", "Ejecución parcial")
            : t("Aguardando envio", "Waiting to send", "Esperando el envío")
      : run.mouse
        ? message[run.status] || message.running
        : run.keyboard
          ? message[run.keyboard_status] || message.running
          : message[run.status] ||
            message[run.keyboard_status] ||
            t("Pronto", "Ready");
  const lockEpoch = useRef(0);
  const lockChannel = useRef("mouse");
  const execute = (channel, confirmLock = false) =>
    task(async () => {
      if (channel === "pair") {
        await startPair(pendingPair.current, confirmLock);
        return;
      }
      if (run[channel]) status(await api().stop(channel));
      else
        status(
          await api().start(
            channel,
            channel === "both" ? config : config[channel],
            confirmLock ? lockEpoch.current : epoch.current,
            confirmLock,
          ),
        );
    });
  const pairLabel = t("Executar mouse e teclado", "Run mouse and keyboard");
  function choosePair(name = "") {
    setPair({
      mouse: run.mouse ? "" : name,
      keyboard: run.keyboard ? "" : name,
    });
    setError("");
    pendingPair.current = null;
    show("pair");
  }
  async function startPair(selection, confirmed) {
    const result = await api().start(
      "both",
      selection.settings,
      selection.epoch,
      confirmed,
    );
    status(result);
    if (result.epoch !== selection.epoch) return;
    configure(selection.settings);
    for (const channel of ["mouse", "keyboard"]) {
      if (selection.names[channel])
        assignProfile({ [channel]: true }, selection.names[channel]);
    }
    pendingPair.current = null;
    show(null);
  }
  function preparePair() {
    task(async () => {
      const selection = {
        settings: { ...config },
        names: { ...pair },
        epoch: epoch.current,
      };
      const loaded = new Map();
      for (const channel of ["mouse", "keyboard"]) {
        const n = pair[channel];
        if (!n) continue;
        if (!loaded.has(n)) loaded.set(n, await api().inspect_profile(n));
        const saved = loaded.get(n)[channel];
        if (!saved) throw new Error("PROFILE_CHANGED");
        selection.settings[channel] =
          channel === "mouse"
            ? { ...mouseDefaults, mode: "custom", ...saved }
            : { ...keyDefaults, ...saved };
      }
      if (!selection.settings.keyboard.keys.length)
        throw new Error("EMPTY_KEYS");
      if (!run.mouse && selection.settings.mouse.lock_cursor) {
        pendingPair.current = selection;
        lockChannel.current = "pair";
        show("confirm-lock");
      } else await startPair(selection, false);
    });
  }
  function btnRun(channel) {
    if (
      channel !== "keyboard" &&
      !run.mouse &&
      config.mouse.lock_cursor === true
    ) {
      lockEpoch.current = epoch.current;
      lockChannel.current = channel;
      show("confirm-lock");
    } else execute(channel);
  }
  const themes = [
    ["system", t("Sistema", "System"), <Monitor size={16} />],
    ["light", t("Claro", "Light"), <Sun size={16} />],
    ["dark", t("Escuro", "Dark"), <Moon size={16} />],
  ];
  const themeControl = (compact = false) => (
    <ChoiceGroup
      label={t("Aparência", "Appearance")}
      value={prefs.theme}
      options={themes}
      compact={compact}
      disabled={!boot || busy}
      onChange={(theme) => preference({ theme })}
    />
  );
  const types = [
    ["mouse", titles.mouse, <MousePointer2 size={15} />],
    ["keyboard", titles.keyboard, <Keyboard size={15} />],
    ["both", t("Mouse e teclado", "Mouse and keyboard"), <Layers size={15} />],
  ];
  const listed = profiles.filter(
    (item) => filter === "all" || item.scope === filter,
  );
  const presetName =
    profile[page] || t("Sem perfil selecionado", "No profile selected");
  return (
    <div className={"shell" + (compact ? " collapsed" : "")}>
      <aside className="sidebar" id="studio-sidebar">
        <div className="brand">
          <img className="logo" src={studioMark} alt="" />
          <div>
            <b>AutoInput</b>
            <small>STUDIO</small>
          </div>
        </div>
        <nav aria-label={t("Navegação principal", "Main navigation")}>
          <p className="navlabel">{t("Automação", "Automation")}</p>
          {nav("mouse", MousePointer2)}
          {nav("keyboard", Keyboard)}
          <p className="navlabel second">{t("Biblioteca", "Library")}</p>
          {nav("profiles", Layers)}
        </nav>
        <div className="side-bottom">
          {nav("settings", Settings2)}
          {nav("help", CircleHelp)}
          <div className="build">
            <Monitor size={14} />
            Windows<span>v{boot?.version ?? "…"}</span>
          </div>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div className="crumb">
            <button
              className="icon-btn rail-toggle"
              aria-controls="studio-sidebar"
              aria-expanded={!compact}
              aria-label={
                compact
                  ? t("Expandir barra lateral", "Expand sidebar")
                  : t("Recolher barra lateral", "Collapse sidebar")
              }
              title={
                compact
                  ? t("Expandir barra lateral", "Expand sidebar")
                  : t("Recolher barra lateral", "Collapse sidebar")
              }
              onClick={() =>
                setRailPreference((v) => ({ ...v, [railSize]: !compact }))
              }
            >
              {compact ? (
                <PanelLeftOpen size={18} />
              ) : (
                <PanelLeftClose size={18} />
              )}
            </button>
            <span>Studio</span>
            <ChevronRight size={13} />
            <strong>{titles[page]}</strong>
          </div>
          <div className="tools">
            {themeControl(true)}
            <button
              className="icon-btn"
              disabled={!boot}
              title={t(
                "Minimizar o Studio e abrir o monitor flutuante",
                "Minimize Studio and open the floating monitor",
                "Minimizar Studio y abrir el monitor flotante",
              )}
              aria-label={t(
                "Abrir monitor flutuante",
                "Open floating monitor",
                "Abrir monitor flotante",
              )}
              onClick={() => api().open_monitor().catch(report)}
            >
              <PictureInPicture2 size={18} />
            </button>
            <span
              role="status"
              className={
                "state " +
                (active
                  ? [run.status, run.keyboard_status].includes("running")
                    ? "working"
                    : "pending"
                  : "")
              }
            >
              <i />
              {boot ? stateLabel : t("Conectando", "Connecting")}
            </span>
            <span className="tool-sep" />
            {active && (
              <button className="stopall" onClick={() => api()[
                [run.status, run.keyboard_status].includes("user_paused") ? "resume_all" : "pause_all"
              ]().then(status).catch(report)}>
                {[run.status, run.keyboard_status].includes("user_paused")
                  ? <><kbd>F8</kbd>{t("Continuar", "Resume", "Continuar")}</>
                  : <><kbd>F9</kbd>{t("Pausar", "Pause", "Pausar")}</>}
              </button>
            )}
            <button
              className="stopall"
              disabled={!active && !run.capture}
              onClick={() => api().stop("all").then(status).catch(report)}
            >
              {t("Parar tudo", "Stop all")}
            </button>
          </div>
        </header>
        <main ref={mainRef}>
          <div
            className={
              "page-title" + (auto || page === "profiles" ? " with-scene" : "")
            }
          >
            <h1>{editing ? editing.name : titles[page]}</h1>
            {editing ? (
              <div className="run-actions">
                <Button disabled={busy} onClick={() => task(closeEditor)}>
                  {t("Cancelar", "Cancel")}
                </Button>
                <Button
                  kind="primary"
                  icon={Save}
                  disabled={busy}
                  onClick={saveEdit}
                >
                  {t("Salvar alterações", "Save changes")}
                </Button>
              </div>
            ) : auto ? (
              <div className="run-actions">
                <Button
                  icon={Layers}
                  disabled={busy || !boot || release?.required || (run.mouse && run.keyboard)}
                  title={
                    !config.keyboard.keys.length
                      ? t(
                          "Adicione uma tecla à macro para iniciar ambos.",
                          "Add a key to the macro to start both.",
                        )
                      : undefined
                  }
                  onClick={() =>
                    config.keyboard.keys.length ? btnRun("both") : choosePair()
                  }
                >
                  {t("Iniciar ambos", "Start both")}
                </Button>
                <Button
                  kind={run[page] ? "stop" : "primary"}
                  icon={run[page] ? Square : Play}
                  disabled={
                    !boot ||
                    busy ||
                    (!run[page] && (release?.required || (page === "keyboard" && !row.keys.length)))
                  }
                  onClick={() => btnRun(page)}
                >
                  {run[page]
                    ? t("Parar execução", "Stop run")
                    : t("Iniciar execução", "Start run")}
                </Button>
              </div>
            ) : page === "profiles" ? (
              <div className="run-actions">
                <Button
                  icon={Layers}
                  disabled={!boot || busy || release?.required || (run.mouse && run.keyboard)}
                  onClick={() => choosePair()}
                >
                  {pairLabel}
                </Button>
                <Button
                  kind="primary"
                  icon={Plus}
                  disabled={!boot}
                  onClick={saveDialog}
                >
                  {t("Salvar perfil", "Save profile")}
                </Button>
              </div>
            ) : null}
            {(auto || page === "profiles") && <StudioScene variant={page} />}
          </div>
          {editing && (
            <div className="editor-tabs">
              <strong>{t("Editar perfil", "Edit profile")}</strong>
              <ChoiceGroup
                label={t("Tipo de perfil", "Profile type")}
                value={page}
                options={types.filter(([id]) => editing.draft[id])}
                onChange={navigate}
                disabled={busy}
              />
            </div>
          )}
          {error && !["rename", "delete", "pair"].includes(dialog) && (
            <div className="alert" role="alert">
              <span>{errorText(error, t)}</span>
              <button
                aria-label={t("Fechar", "Close")}
                onClick={() => setError("")}
              >
                <X size={15} />
              </button>
            </div>
          )}
          {[run.status, run.keyboard_status].includes("studio_protected") && (
            <div className="update" role="status">
              <Info size={17} />
              <span>{t("O Studio bloqueia a entrada automática na própria interface. Para continuar, ative o destino. Para cliques, mova também o cursor até ele.",
                "Studio blocks automated input on its own interface. To continue, activate the destination. For clicks, also move the pointer there.",
                "Studio bloquea la entrada automática en su propia interfaz. Para continuar, activa el destino. Para los clics, mueve también el cursor allí.")}</span>
            </div>
          )}
          {release && (
            <div className={"update release-notice" + (release.required ? " required" : "")}
              role={release.required ? "alert" : "status"}>
              <span>
                <strong>{release.required
                  ? release.reason === "security"
                    ? t("Atualização de segurança obrigatória", "Required security update", "Actualización de seguridad obligatoria")
                    : t("Atualização obrigatória", "Required update", "Actualización obligatoria")
                  : t("Atualização disponível", "Update available")} · {release.version}</strong>
                {release.required && <small>{t("Instale a nova versão para voltar a executar as automações.",
                  "Install the new version to resume automation.", "Instala la nueva versión para reanudar la automatización.")}</small>}
              </span>
              <Button icon={ArrowDownToLine} onClick={() => api().open_release().catch(report)}>
                {t("Baixar instalador", "Download installer", "Descargar instalador")}
              </Button>
            </div>
          )}
          {auto && (
            <div className="columns">
              <fieldset
                className="left-column"
                ref={settingsPanel}
                tabIndex={-1}
                aria-label={titles[page]}
                disabled={run[page] || busy || !boot}
              >
                {page === "mouse" ? (
                  <MouseSettings row={row} set={change} t={t} />
                ) : (
                  <KeyboardSettings
                    row={row}
                    set={change}
                    t={t}
                    capturing={run.capture}
                    capture={(v) => api().capture(v).catch(report)}
                  />
                )}
                <Destination row={row} t={t} choose={openTarget} />
                {page === "mouse" && (
                  <AreaPanel row={row} set={change} t={t} pick={selectArea} />
                )}
              </fieldset>
              <aside className="right-column">
                <Rhythm channel={page} row={row} t={t} running={run[page]} />
                {!editing && (
                  <section className="profile-summary">
                    <div className="panel-head">
                      <div>
                        <Layers size={17} />
                        <h2>{t("Perfil atual", "Current profile")}</h2>
                      </div>
                    </div>
                    <strong>{presetName}</strong>
                    {modified[page] && (
                      <small>{t("Alterações locais", "Local changes")}</small>
                    )}
                    <div className="profile-save-actions">
                      {profile[page] && (
                        <Button icon={Save} kind="primary" disabled={busy || !changedChannels.length}
                          onClick={saveLoadedProfile}>
                          {t("Salvar alterações", "Save changes", "Guardar cambios")}
                        </Button>
                      )}
                      <Button
                        icon={profile[page] ? Plus : Save}
                        disabled={!boot || busy}
                        onClick={saveDialog}
                      >
                        {profile[page] ? t("Salvar como…", "Save as…", "Guardar como…")
                          : t("Salvar como perfil", "Save as profile")}
                      </Button>
                    </div>
                  </section>
                )}
              </aside>
            </div>
          )}
          {page === "profiles" && (
            <>
              <Panel
                icon={Layers}
                title={t("Perfis salvos", "Saved profiles")}
                action={<span className="counter">{profiles.length}</span>}
              >
                <ChoiceGroup
                  label={t("Tipo de perfil", "Profile type")}
                  value={filter}
                  onChange={setFilter}
                  options={[["all", t("Todos", "All")], ...types]}
                />
                {listed.length ? (
                  listed.map(({ name: n, scope: kind, revision }) => (
                    <div className="list-row" key={n}>
                      <span className="target-icon">
                        {types.find(([id]) => id === kind)?.[2]}
                      </span>
                      <div className="profile-label">
                        <strong>{n}</strong>
                        <small>{types.find(([id]) => id === kind)?.[1]}</small>
                      </div>
                      <Button
                        disabled={busy}
                        icon={FolderOpen}
                        onClick={() =>
                          task(async () =>
                            apply(await api().load_profile(n), n),
                          )
                        }
                      >
                        {t("Carregar", "Load")}
                      </Button>
                      <div className="profile-actions">
                        {kind === "both" && (
                          <button
                            className="icon-btn"
                            aria-label={pairLabel}
                            title={pairLabel}
                            disabled={busy || release?.required || (run.mouse && run.keyboard)}
                            onClick={() => choosePair(n)}
                          >
                            <Play size={16} />
                          </button>
                        )}
                        {[
                          [
                            Pencil,
                            t("Editar perfil", "Edit profile"),
                            () =>
                              editProfile({ name: n, scope: kind, revision }),
                          ],
                          [
                            TextCursorInput,
                            t("Renomear perfil", "Rename profile"),
                            () => manage({ name: n, revision }, "rename"),
                          ],
                          [
                            Trash2,
                            t("Excluir perfil", "Delete profile"),
                            () => manage({ name: n, revision }, "delete"),
                          ],
                        ].map(([Icon, label, act]) => (
                          <button
                            key={label}
                            className="icon-btn"
                            title={label}
                            aria-label={label}
                            disabled={busy}
                            onClick={act}
                          >
                            <Icon size={16} />
                          </button>
                        ))}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="empty">
                    <Layers size={34} />
                    <h3>{t("Nenhum perfil salvo", "No saved profiles")}</h3>
                    <p>
                      {t(
                        "Salve um perfil para reutilizar suas configurações.",
                        "Save a profile to reuse your settings.",
                      )}
                    </p>
                  </div>
                )}
              </Panel>
              <div className="file-actions">
                <Button
                  icon={ArrowDownToLine}
                  disabled={busy}
                  onClick={() =>
                    task(async () => apply(await api().import_config(), ""))
                  }
                >
                  {t("Importar JSON", "Import JSON")}
                </Button>
                <Button
                  icon={ArrowUpFromLine}
                  disabled={busy}
                  onClick={() =>
                    task(async () => {
                      if (await api().export_config(config))
                        notify(
                          t("Configuração exportada", "Configuration exported"),
                        );
                    })
                  }
                >
                  {t("Exportar JSON", "Export JSON")}
                </Button>
              </div>
            </>
          )}
          {page === "settings" && (
            <Panel icon={Settings2} title={t("Interface", "Interface")}>
              <div className="pref">
                <span>{t("Idioma", "Language")}</span>
                <ChoiceGroup
                  label={t("Idioma", "Language")}
                  value={prefs.language}
                  options={[
                    ["pt-BR", "Português", <img src={brazil} alt="" />],
                    ["en-US", "English", <img src={usa} alt="" />],
                    ["es-ES", "Español", <img src={spain} alt="" />],
                  ]}
                  onChange={(language) => preference({ language })}
                />
              </div>
              <div className="pref">
                <span>{t("Aparência", "Appearance")}</span>
                {themeControl()}
              </div>
              <div className="pref">
                <span>{t("Janela", "Window")}</span>
                <Button
                  icon={Maximize}
                  onClick={() => api().fullscreen().catch(report)}
                >
                  {t("Alternar tela cheia", "Toggle fullscreen")}
                </Button>
              </div>
              <div className="pref">
                <span>{t("Versão instalada", "Installed version", "Versión instalada")} · {boot?.version}</span>
                <Button icon={RefreshCw} disabled={checkState === "checking"} onClick={async () => {
                  setCheckState("checking");
                  try { setCheckState((await api().update_info()).state); }
                  catch { setCheckState("unavailable"); }
                }}>{t("Buscar atualizações", "Check for updates", "Buscar actualizaciones")}</Button>
              </div>
              <small role="status">{{
                checking: t("Consultando o GitHub…", "Checking GitHub…", "Consultando GitHub…"),
                current: !release && t("Você está na versão atual.", "You’re up to date.", "Ya tienes la versión actual."),
                unavailable: t("Não foi possível consultar o GitHub. Tente novamente.", "Couldn’t check GitHub. Try again.", "No se pudo consultar GitHub. Inténtalo de nuevo."),
              }[checkState]}</small>
            </Panel>
          )}
          {page === "help" && (
            <Panel
              icon={BookOpen}
              title={t("Usando o AutoInput", "Using AutoInput")}
            >
              {[
                [
                  t("Mouse e áreas", "Mouse and areas"),
                  t(
                    "Escolha um modo, selecione o destino e clique em Iniciar execução. Para marcar uma área, selecione uma janela, clique em Marcar área e arraste sobre o alvo. Esc cancela.",
                    "Pick a mode and target, then start the run. To mark an area, select a window, choose Mark area and drag over the target. Esc cancels.",
                  ),
                ],
                [
                  titles.keyboard,
                  t(
                    "Use Capturar tecla para adicionar cada tecla na ordem desejada. Clique em uma tecla da sequência para removê-la.",
                    "Use Capture key to add each key in order. Click a key in the sequence to remove it.",
                  ),
                ],
                [
                  t("Perfis e parada", "Profiles and stopping"),
                  t(
                    "F9 pausa o mouse e o teclado. F8 continua do ponto da pausa, mesmo com outra janela ativa.",
                    "F9 pauses mouse and keyboard. F8 resumes where you paused, even in another window.",
                    "F9 pausa el ratón y el teclado. F8 continúa desde la pausa, incluso en otra ventana.",
                  ),
                ],
              ].map(([h, p]) => (
                <div key={h} className="help">
                  <h3>{h}</h3>
                  <p>{p}</p>
                </div>
              ))}
            </Panel>
          )}
          {picking && (
            <div role="status" className="toast">
              {t(
                "Ative a janela de destino e marque a área. Esc cancela.",
                "Activate the target and mark the area. Esc cancels.",
              )}
              <Button onClick={() => api().cancel_area().catch(report)}>
                {t("Cancelar (Esc)", "Cancel (Esc)")}
              </Button>
            </div>
          )}
          {notice && (
            <div className="toast" role="status">
              <Check size={16} />
              {notice}
            </div>
          )}
        </main>
      </div>
      {dialog === "pair" && (
        <Modal
          title={pairLabel}
          close={() => {
            show(null);
            setError("");
          }}
          closeLabel={t("Fechar", "Close")}
        >
          {["mouse", "keyboard"].map((channel) => (
            <div key={channel} className="pair-field">
              <span>{titles[channel]}</span>
              <Dropdown
                label={titles[channel]}
                value={pair[channel] ? "saved:" + pair[channel] : "current"}
                disabled={busy || run[channel]}
                options={[
                  ["current", t("Configuração atual", "Current settings")],
                  ...profiles
                    .filter((p) => p.scope === channel || p.scope === "both")
                    .map((p) => ["saved:" + p.name, p.name]),
                ]}
                onChange={(id) => {
                  setError("");
                  setPair((v) => ({
                    ...v,
                    [channel]: id === "current" ? "" : id.slice(6),
                  }));
                }}
              />
            </div>
          ))}
          <p className="support">
            {t(
              "F9 pausa as duas automações. F8 continua.",
              "F9 pauses both automations. F8 resumes.",
              "F9 pausa ambas automatizaciones. F8 continúa.",
            )}
          </p>
          {error && (
            <p className="alert" role="alert">
              {errorText(error, t)}
            </p>
          )}
          <div className="dialog-foot">
            <Button
              onClick={() => {
                show(null);
                setError("");
              }}
            >
              {t("Cancelar", "Cancel")}
            </Button>
            <Button
              kind="primary"
              icon={Play}
              disabled={busy}
              onClick={preparePair}
            >
              {t("Iniciar ambos", "Start both")}
            </Button>
          </div>
        </Modal>
      )}
      {dialog === "confirm-lock" && (
        <Modal
          title={t(
            "Iniciar com o cursor travado?",
            "Start with the cursor locked?",
          )}
          close={() => show(null)}
          closeLabel={t("Fechar", "Close")}
        >
          <p>
            {t(
              "O mouse ficará restrito à área de clique atual. Pressione ",
              "Your pointer will stay inside the current click area. Press ",
            )}
            <kbd>F9</kbd>
            {t(
              " para pausar e liberar o mouse. F8 continua e reativa a trava na janela de destino.",
              " to pause and release the pointer. F8 resumes and locks it again in the target window.",
              " para pausar y liberar el cursor. F8 continúa y vuelve a bloquearlo en la ventana de destino.",
            )}
          </p>
          <div className="dialog-foot">
            <Button autoFocus onClick={() => show(null)}>
              {t("Cancelar", "Cancel")}
            </Button>
            <Button
              kind="primary"
              onClick={() => {
                show(null);
                execute(lockChannel.current, true);
              }}
            >
              {t("Travar e iniciar", "Lock and start")}
            </Button>
          </div>
        </Modal>
      )}
      {dialog === "target" && (
        <Modal
          title={t("Escolher janela", "Choose window")}
          close={() => show(null)}
          closeLabel={t("Fechar", "Close")}
        >
          <label className="search">
            <Search size={17} />
            <input
              aria-label={t("Buscar janela", "Search windows")}
              placeholder={t(
                "Buscar por janela ou aplicativo",
                "Search by window or app",
              )}
              value={query}
              onChange={(e) => search(e.target.value)}
            />
          </label>
          <div className="window-list">
            {[null, ...windows]
              .filter(
                (w) =>
                  !w ||
                  (w.title + " " + w.executable)
                    .toLowerCase()
                    .includes(query.toLowerCase()),
              )
              .map((w) => (
                <button
                  key={w?.hwnd ?? "any"}
                  className="target"
                  onClick={() => {
                    change(
                      page === "mouse"
                        ? {
                            target: w,
                            lock_cursor:
                              w?.hwnd === row.target?.hwnd &&
                              row.lock_cursor === true,
                            areas:
                              w?.hwnd === row.target?.hwnd ? row.areas : [],
                          }
                        : { target: w },
                    );
                    show(null);
                  }}
                >
                  <WindowIcon target={w} />
                  <span>
                    <strong>
                      {w?.title || t("Qualquer janela", "Any window")}
                    </strong>
                    <small>
                      {w?.executable ||
                        t("Usar a janela ativa", "Use active window")}
                    </small>
                  </span>
                  {w?.hwnd === row.target?.hwnd ? (
                    <Check size={16} />
                  ) : (
                    <ChevronRight size={15} />
                  )}
                </button>
              ))}
          </div>
          <div className="dialog-foot">
            <Button icon={RefreshCw} disabled={loadingWindows} onClick={scan}>
              {loadingWindows
                ? t("Buscando…", "Searching…")
                : t("Atualizar lista", "Refresh list")}
            </Button>
          </div>
        </Modal>
      )}
      {["rename", "delete"].includes(dialog) && (
        <Modal
          title={
            dialog === "delete"
              ? t("Excluir perfil", "Delete profile")
              : t("Renomear perfil", "Rename profile")
          }
          close={() => {
            show(null);
            setError("");
          }}
          closeLabel={t("Fechar", "Close")}
        >
          <form
            onSubmit={(e) => {
              e.preventDefault();
              finishManagement();
            }}
          >
            {dialog === "delete" ? (
              <p>
                {t(
                  "Excluir permanentemente este perfil?",
                  "Permanently delete this profile?",
                )}{" "}
                <strong>{selected.name}</strong>
              </p>
            ) : (
              <label className="field">
                <span>{t("Nome do perfil", "Profile name")}</span>
                <input
                  required
                  autoFocus
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </label>
            )}
            {error && (
              <p className="alert" role="alert">
                {errorText(error, t)}
              </p>
            )}
            <div className="dialog-foot">
              <Button
                autoFocus={dialog === "delete"}
                onClick={() => {
                  show(null);
                  setError("");
                }}
              >
                {t("Cancelar", "Cancel")}
              </Button>
              <button
                type="submit"
                className={"btn " + (dialog === "delete" ? "stop" : "primary")}
                disabled={busy || (dialog === "rename" && !name.trim())}
              >
                {dialog === "delete"
                  ? t("Excluir", "Delete")
                  : t("Renomear", "Rename")}
              </button>
            </div>
          </form>
        </Modal>
      )}
      {dialog === "save" && (
        <Modal
          title={t("Salvar perfil", "Save profile")}
          close={() => show(null)}
          closeLabel={t("Fechar", "Close")}
        >
          <form
            onSubmit={(e) => {
              e.preventDefault();
              save();
            }}
          >
            <label className="field">
              <span>{t("Nome do perfil", "Profile name")}</span>
              <input
                autoFocus
                value={name}
                required
                onChange={(e) => {
                  setName(e.target.value);
                  setConfirm(false);
                }}
              />
            </label>
            <div className="save-scope">
              <span className="field-title">
                {t("Tipo de perfil", "Profile type")}
              </span>
              <ChoiceGroup
                label={t("Tipo de perfil", "Profile type")}
                value={scope}
                options={types}
                onChange={(kind) => {
                  setScope(kind);
                  setConfirm(false);
                }}
              />
            </div>
            <p className="support">
              {confirm
                ? t(
                    "Um perfil com esse nome já existe. Substituir as configurações?",
                    "A profile with this name already exists. Replace its settings?",
                  )
                : null}
            </p>
            <div className="dialog-foot">
              <Button onClick={() => show(null)}>
                {t("Cancelar", "Cancel")}
              </Button>
              <button className="btn primary" disabled={!name.trim() || busy}>
                <Save size={16} />
                {confirm ? t("Substituir", "Replace") : t("Salvar", "Save")}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")).render(<App />);
