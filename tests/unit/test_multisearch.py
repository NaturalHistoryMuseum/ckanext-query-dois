from types import SimpleNamespace
from unittest.mock import Mock

from ckanext.query_dois.routes import _helpers


def test_multisearch_includes_each_public_datasets_license(monkeypatch):
    """Keep license metadata associated with each accessible dataset."""
    doi = SimpleNamespace(
        doi='10.1234/example',
        get_resource_ids=lambda: ['a', 'b'],
        resource_counts={'a': 1, 'b': 2},
        count=3,
    )
    packages = [
        {
            'id': key,
            'name': key,
            'title': key.upper(),
            'resources': [{'id': key, 'name': key, 'datastore_active': True}],
        }
        for key in ('a', 'b')
    ]
    packages[0].update(
        license_id='cc-by',
        license_title='CC BY',
        license_url='https://creativecommons.org/licenses/by/4.0/',
    )
    packages[1].update(license_id='cc0', license_title='CC0', license_url=None)

    action = Mock(return_value=packages)
    monkeypatch.setattr(_helpers.toolkit, 'get_action', lambda name: action)
    monkeypatch.setattr(_helpers, 'get_stats', lambda doi: (0, 0, None))
    monkeypatch.setattr(_helpers, 'create_current_slug', Mock(return_value='slug'))
    monkeypatch.setattr(_helpers.toolkit, 'render', lambda template, context: context)

    context = _helpers.render_multisearch_doi_page(doi)
    result = context['packages']
    assert result['a']['license_id'] == 'cc-by'
    assert result['a']['license_title'] == 'CC BY'
    assert result['a']['license_url'] == packages[0]['license_url']
    assert result['b']['license_title'] == 'CC0'
    assert 'license_url' not in result['b']
    action.assert_called_once()
