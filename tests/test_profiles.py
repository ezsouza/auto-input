import tempfile
import unittest
from pathlib import Path

from pynput.keyboard import Key, KeyCode

from core.auto_keyboard import AutoKeyboard
from core.profiles import ProfileStore


class ProfileTests(unittest.TestCase):
    def test_edit_rename_and_delete_require_current_revision(self):
        with tempfile.TemporaryDirectory() as folder:
            store = ProfileStore(Path(folder) / "profiles.db")
            store.save("Mouse", {"mouse": {"repeat": "2"}})
            first = store.catalog()[0]["revision"]
            store.update("Mouse", first, {"mouse": {"repeat": "5"}})
            with self.assertRaisesRegex(ValueError, "PROFILE_CHANGED"):
                store.delete("Mouse", first)
            store.rename("Mouse", store.catalog()[0]["revision"], " MOUSE ")
            row = store.catalog()[0]
            self.assertEqual(row["name"], "MOUSE")
            self.assertEqual(store.load("mouse")["mouse"]["repeat"], "5")
            store.save("Teclado", {"keyboard": {}})
            with self.assertRaisesRegex(ValueError, "PROFILE_NAME_TAKEN"):
                store.rename("MOUSE", row["revision"], "teclado")
            store.delete("MOUSE", row["revision"])
            self.assertEqual(store.names(), ["Teclado"])

    def test_named_profiles_survive_reopening_and_update_independently(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "profiles.sqlite3"
            store = ProfileStore(path)
            first = {"mouse": {"repeat": "10"}, "keyboard": {"keys": ["enter"]}}
            second = {"mouse": {"repeat": "2"}, "keyboard": {"keys": ["tab"]}}
            store.save("  Coleta rápida  ", first)
            store.save("Macro / teclas", second)
            reopened = ProfileStore(path)
            self.assertEqual(reopened.names(), ["Coleta rápida", "Macro / teclas"])
            self.assertEqual(reopened.load("COLETA RÁPIDA"), first)
            with self.assertRaises(FileExistsError):
                reopened.save("coleta rápida", second)
            self.assertEqual(reopened.load("Coleta rápida"), first)
            reopened.save("Coleta rápida", second, overwrite=True)
            self.assertEqual(store.load("Coleta rápida"), second)
            self.assertEqual(store.load("Macro / teclas"), second)
            with self.assertRaises(ValueError):
                reopened.save("  ", first)

    def test_key_order_repetition_and_virtual_codes_round_trip(self):
        keys = [Key.enter, KeyCode(vk=65, char="A"), Key.shift_r,
                KeyCode.from_vk(96, _scan=82), Key.enter]
        decoded = [AutoKeyboard.decode_key(AutoKeyboard.encode_key(k)) for k in keys]
        self.assertEqual(decoded, keys)
        self.assertEqual(decoded[1].vk, 65)
        self.assertEqual(decoded[3]._scan, 82)
        self.assertEqual(AutoKeyboard.decode_key("é"), KeyCode.from_char("é"))
        self.assertEqual(AutoKeyboard.decode_key("Key.f5"), Key.f5)
        self.assertEqual(AutoKeyboard.decode_key("<96>"), KeyCode.from_vk(96))
        with self.assertRaises(ValueError):
            AutoKeyboard.decode_key("unknown key")
