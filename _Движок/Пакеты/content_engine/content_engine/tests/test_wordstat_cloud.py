"""Облачный Вордстат, список фраз (`top`): фраза с нулевой частотой приходит без поля `count` — это ноль, а не сбой
сбора спроса (1.6.3: `demand collect` падал KeyError 'count' на новом направлении)."""
from content_engine.adapters import wordstat
from content_engine.core.instance import Instance

from .conftest import TODAY


def test_top_phrase_without_count_is_zero(project, monkeypatch):
    class Client:
        def call(self, method, endpoint, json=None):
            return {"results": [{"phrase": "этрн", "count": "246201"}, {"phrase": "этрн редкая"}],
                    "associations": [{"phrase": "эпд"}]}
    monkeypatch.setenv("YANDEX_SEARCH_API_KEY", "x")
    monkeypatch.setenv("YANDEX_FOLDER_ID", "x")
    real = wordstat.CloudWordstat.__init__

    def init(self, instance):
        real(self, instance)
        self.client = Client()
    monkeypatch.setattr(wordstat.CloudWordstat, "__init__", init)
    results, assoc = wordstat.CloudWordstat(Instance(project, today=TODAY)).top("этрн", 10)
    assert results == [("этрн", 246201.0), ("этрн редкая", 0.0)] and assoc == [("эпд", 0.0)]
