"""Perfis locais de configuração do AutoInput."""
import json
import hashlib
import os
import sqlite3
import unicodedata
from contextlib import closing, contextmanager
from pathlib import Path


class ProfileStore:
    def __init__(self, path=None):
        if path is None:
            local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
            path = local / "AutoInput" / "profiles.sqlite3"
        self.path = Path(path)

    @contextmanager
    def _database(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.create_function("profile_revision", 2, lambda name, data:
                               hashlib.sha256((name + "\0" + data).encode("utf-8")).hexdigest())
            db.execute("CREATE TABLE IF NOT EXISTS profiles "
                       "(id TEXT PRIMARY KEY, name TEXT NOT NULL, settings TEXT NOT NULL)")
            yield db

    @staticmethod
    def _id(name):
        return unicodedata.normalize("NFC", name.strip()).casefold()

    def names(self):
        with self._database() as db:
            return [row[0] for row in db.execute("SELECT name FROM profiles ORDER BY id")]

    def catalog(self):
        with self._database() as db:
            query = """SELECT name, profile_revision(name, settings), CASE
                WHEN json_type(settings, '$.mouse') = 'object' AND json_type(settings, '$.keyboard') = 'object' THEN 'both'
                WHEN json_type(settings, '$.keyboard') = 'object' THEN 'keyboard'
                ELSE 'mouse' END FROM profiles ORDER BY id"""
            return [{"name": name, "scope": scope, "revision": revision} for name, revision, scope in db.execute(query)]

    def _change(self, query, values, name, revision):
        with self._database() as db:
            try:
                result = db.execute(query + " WHERE id=? AND profile_revision(name, settings)=?",
                                    (*values, self._id(name), revision))
            except sqlite3.IntegrityError as exc:
                raise ValueError("PROFILE_NAME_TAKEN") from exc
            if not result.rowcount:
                raise ValueError("PROFILE_CHANGED")

    def rename(self, name, revision, new_name):
        new_name = new_name.strip()
        if not new_name:
            raise ValueError("PROFILE_EMPTY_NAME")
        self._change("UPDATE profiles SET id=?, name=?", (self._id(new_name), new_name), name, revision)

    def update(self, name, revision, settings):
        self._change("UPDATE profiles SET settings=?", (json.dumps(settings, ensure_ascii=False),), name, revision)

    def update_channels(self, name, revision, settings):
        try:
            saved = self.load(name)
        except KeyError:
            raise ValueError("PROFILE_CHANGED") from None
        if not settings or not settings.keys() <= saved.keys():
            raise ValueError("PROFILE_CHANGED")
        self.update(name, revision, {**saved, **settings})

    def delete(self, name, revision):
        self._change("DELETE FROM profiles", (), name, revision)

    def save(self, name, settings, *, overwrite=False):
        name = name.strip()
        if not name:
            raise ValueError("Empty profile name")
        query = "INSERT INTO profiles (id, name, settings) VALUES (?, ?, ?)"
        if overwrite:
            query += " ON CONFLICT(id) DO UPDATE SET name=excluded.name, settings=excluded.settings"
        with self._database() as db:
            try:
                db.execute(query, (self._id(name), name, json.dumps(settings, ensure_ascii=False)))
            except sqlite3.IntegrityError as exc:
                raise FileExistsError(name) from exc

    def load(self, name):
        with self._database() as db:
            row = db.execute("SELECT settings FROM profiles WHERE id=?", (self._id(name),)).fetchone()
        if row is None:
            raise KeyError(name)
        return json.loads(row[0])
