import React from "react";
import * as Select from "@radix-ui/react-select";
import * as Dialog from "@radix-ui/react-dialog";
import { Check, ChevronDown, X } from "lucide-react";

export function Button({
  icon: Icon,
  kind = "secondary",
  children,
  className = "",
  ...props
}) {
  return (
    <button type="button" className={`btn ${kind} ${className}`} {...props}>
      {Icon && <Icon size={16} aria-hidden="true" />}
      {children}
    </button>
  );
}
export function ChoiceGroup({
  label,
  value,
  options,
  onChange,
  compact = false,
  disabled,
}) {
  return (
    <div
      role="group"
      aria-label={label}
      className={"choices" + (compact ? " compact" : "")}
    >
      {options.map(([id, text, artwork]) => (
        <button
          type="button"
          key={id}
          title={text}
          aria-label={text}
          aria-pressed={value === id}
          disabled={disabled}
          onClick={() => {
            if (value !== id) onChange(id);
          }}
        >
          {artwork}
          <span>{text}</span>
        </button>
      ))}
    </div>
  );
}
export function Dropdown({ label, value, options, onChange, disabled }) {
  return (
    <Select.Root value={value} onValueChange={onChange} disabled={disabled}>
      <Select.Trigger aria-label={label} className="select">
        <Select.Value />
        <Select.Icon>
          <ChevronDown size={15} />
        </Select.Icon>
      </Select.Trigger>
      <Select.Portal>
        <Select.Content className="options" position="popper" sideOffset={5}>
          <Select.Viewport>
            {options.map(([id, text]) => (
              <Select.Item key={id} value={id} className="option">
                <Select.ItemText>{text}</Select.ItemText>
                <Select.ItemIndicator>
                  <Check size={15} />
                </Select.ItemIndicator>
              </Select.Item>
            ))}
          </Select.Viewport>
        </Select.Content>
      </Select.Portal>
    </Select.Root>
  );
}
export function Modal({ title, close, children, closeLabel }) {
  return (
    <Dialog.Root
      open
      onOpenChange={(open) => {
        if (!open) close();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay className="shade" />
        <Dialog.Content className="modal" aria-describedby={undefined}>
          <header>
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close className="icon-btn" aria-label={closeLabel}>
              <X size={19} />
            </Dialog.Close>
          </header>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
export function NumberField({
  label,
  value,
  onChange,
  min = 0,
  max,
  step = 1,
  unit,
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <span className="number">
        <input
          type="number"
          required
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={(e) => onChange(e.target.value)}
        />
        {unit && <small>{unit}</small>}
      </span>
    </label>
  );
}
export function Toggle({ checked, onChange, children }) {
  return (
    <label className="toggle">
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
      />
      <span aria-hidden="true" />
      {children}
    </label>
  );
}
export function Panel({ icon: Icon, title, action, children }) {
  return (
    <section className="panel">
      <header className="panel-head">
        <div>
          <Icon size={18} />
          <h2>{title}</h2>
        </div>
        {action}
      </header>
      {children}
    </section>
  );
}
