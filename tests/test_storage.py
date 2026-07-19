import json
import tempfile
import os
import sys

from data.storage import DataStore
from models.user import User
from models.project import Project
from models.task import Task


def test_save_load_roundtrip(tmp_path):
    path = tmp_path / "data.json"
    ds = DataStore(path=str(path))

    ds._create_empty()

    u = User(name="Alice", email="a@example.com")
    ds.add_user(u)

    p = Project(title="Proj", owner_id=u.id)
    ds.add_project(p)

    t = Task(title="Do it")
    ds.add_task(p.id, t)

    ds.save()

    ds2 = DataStore(path=str(path))
    ds2.load()

    assert len(ds2.users) == 1
    assert len(ds2.projects) == 1
    assert ds2.projects[0].tasks[0].title == "Do it"


def test_validation_backups(tmp_path):
    path = tmp_path / "data.json"

    with open(path, "w", encoding="utf-8") as f:
        f.write("not-a-json")

    ds = DataStore(path=str(path))
    ds.load()

    assert os.path.exists(str(path))


def test_find_and_complete_task(tmp_path):
    path = tmp_path / "data.json"
    ds = DataStore(path=str(path))
    ds._create_empty()

    u = User(name="Alice", email="a@example.com")
    ds.add_user(u)

    p = Project(title="Project1", owner_id=u.id)
    ds.add_project(p)

    t = Task(title="Task1")
    ds.add_task(p.id, t)

    assert ds.find_user_by_name("Alice") is not None
    assert ds.find_project_by_title("Project1") is not None
    assert ds.find_project_by_id(p.id) is not None
    assert ds.find_user_by_id(u.id) is not None
    assert len(ds.get_projects_for_user(u.id)) == 1

    assert ds.complete_task(p.id, t.id) is True
    assert t.status == "done"

    assert ds.complete_task(9999, t.id) is False
    assert ds.find_user_by_name("Bob") is None
    assert ds.find_project_by_title("Unknown") is None
