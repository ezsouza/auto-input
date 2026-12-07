"""Translucent Windows Forms picker over the target's client rectangle."""
from contextlib import ExitStack

import clr
import win32gui

clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
from System.Drawing import Color, Pen, Point, Rectangle, Size, SolidBrush
from System.Drawing.Drawing2D import SmoothingMode
from System.Windows.Forms import (AutoScaleMode, Button, Cursors, FlatStyle, Form,
                                  FormBorderStyle, FormStartPosition, Label, MouseButtons, Timer)


def _bounds(hwnd):
    x, y = win32gui.ClientToScreen(hwnd, (0, 0))
    _, _, width, height = win32gui.GetClientRect(hwnd)
    return Rectangle(x, y, width, height)


def select_rectangle(manager, target, areas, hint, cancel_label, cancel):
    bounds = _bounds(target.hwnd)
    w, h = bounds.Width, bounds.Height
    if min(w, h) < 2 or not manager.is_window_active(target):
        return {"error": "PICK_FOCUS"}
    result = {"area": None}
    start = cursor = None
    with ExitStack() as resources:
        use = resources.enter_context
        form, timer = use(Form()), use(Timer())
        form.FormBorderStyle = getattr(FormBorderStyle, "None")
        form.AutoScaleMode = getattr(AutoScaleMode, "None")
        form.StartPosition = FormStartPosition.Manual
        form.Bounds = bounds
        form.TopMost, form.ShowInTaskbar, form.Opacity = True, False, .68
        form.BackColor = Color.FromArgb(19, 29, 39)
        form.Cursor = Cursors.Cross
        cancel_button = Button()
        cancel_button.Text, cancel_button.AutoSize = cancel_label, True
        cancel_button.FlatStyle = FlatStyle.Flat
        cancel_button.BackColor, cancel_button.ForeColor = Color.Azure, Color.Black
        cancel_button.Cursor = Cursors.Hand
        cancel_button.Click += lambda *_: form.Close()
        form.Controls.Add(cancel_button)
        form.CancelButton = cancel_button
        caption = Label()
        caption.Text, caption.AutoSize = hint, True
        caption.ForeColor, caption.BackColor = Color.White, form.BackColor
        caption.MaximumSize = Size(max(1, w - cancel_button.PreferredSize.Width - 36), 0)
        caption.Visible = w > 240
        form.Controls.Add(caption)
        text_width = caption.PreferredSize.Width + 8 if w > 240 else 0
        left = max(0, (w - text_width - cancel_button.PreferredSize.Width) // 2)
        caption.Location = Point(left, 15)
        cancel_button.Location = Point(left + text_width, 6)

        glow = use(Pen(Color.Turquoise, 5.0))
        light = use(Pen(Color.Azure, 2.0))
        shadow = use(Pen(Color.FromArgb(16, 44, 56), 5.0))
        tint = use(SolidBrush(Color.FromArgb(86, 139, 156)))
        white = use(SolidBrush(Color.White))

        def paint(_, event):
            g = event.Graphics
            g.SmoothingMode = SmoothingMode.AntiAlias
            for n, (x1, y1, x2, y2) in enumerate(areas, 1):
                x, y = round(x1*(w-1)), round(y1*(h-1))
                g.DrawRectangle(light, x, y, round(x2*(w-1))-x, round(y2*(h-1))-y)
                g.DrawString(str(n), form.Font, white, float(x), float(y))
            if cursor is None:
                return
            x, y = cursor
            if start is not None:
                x1, x2 = sorted((x, start[0]))
                y1, y2 = sorted((y, start[1]))
                rect = Rectangle(x1, y1, x2-x1, y2-y1)
                g.FillRectangle(tint, rect)
                g.DrawRectangle(glow, rect)
                g.DrawRectangle(light, rect)
                for cx, cy in ((x1,y1),(x1,y2),(x2,y1),(x2,y2)):
                    g.FillEllipse(white, cx-3, cy-3, 6, 6)
            radius = max(22, round(g.DpiX / 4))
            for pen in (shadow, light):
                g.DrawEllipse(pen, x-radius//2, y-radius//2, radius, radius)
                for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                    g.DrawLine(pen, x+dx*6, y+dy*6, x+dx*radius, y+dy*radius)

        def move(_, event):
            nonlocal cursor
            cursor = (event.X, event.Y)
            form.Invalidate()

        def press(_, event):
            nonlocal start
            if event.Button == MouseButtons.Left:
                start = (event.X, event.Y)
                form.Capture = True
                move(None, event)

        def finish(_, event):
            if start is None or event.Button != MouseButtons.Left:
                return
            if manager.get_window_hwnd(target) and _bounds(target.hwnd) == bounds:
                xs = sorted(max(0, min(1, x / (w-1))) for x in (start[0], event.X))
                ys = sorted(max(0, min(1, y / (h-1))) for y in (start[1], event.Y))
                result["area"] = [xs[0], ys[0], xs[1], ys[1]]
            form.Close()

        def check(_, event):
            if cancel.exists():
                form.Close()
            elif not manager.get_window_hwnd(target):
                result.clear()
                result["error"] = "PICK_CLOSED"
                form.Close()

        form.Paint += paint
        form.MouseMove += move
        form.MouseDown += press
        form.MouseUp += finish
        timer.Interval = 60
        timer.Tick += check
        timer.Start()
        form.ShowDialog()
    return result
