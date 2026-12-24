import utils

utils.set_search_paths(__file__)

results, tempdir = utils.import_mocked()


def test_summary():
    """Test the summary page"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        rv = c.get('/')
        assert rv.status_code == 200
        assert b'Summary for build on 2020-01-01' in rv.data


def test_invalid_platform():
    """Test the platform page with an invalid platform ID"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/999', '/?p=platform&plat=999'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Invalid platform requested' in rv.data


def test_platform():
    """Test the platform page"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/3', '/?p=platform&plat=3'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Platform: Coverage' in rv.data
            assert b'The build scripts can also be found' in rv.data
            assert b'All log files for this platform<' in rv.data


def test_invalid_component():
    """Test the component page with an invalid component ID"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/comp/999', '/?comp=999'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Unknown component.' in rv.data


def test_component():
    """Test the component page"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/comp/5', '/?comp=5'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'All IMP.em test results for build' in rv.data
            assert b'Name of the Python or C++ file ' in rv.data


def test_badge():
    """Test the status badge"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/badge.svg', '/?p=stat'):
            rv = c.get(url)
            assert rv.status_code == 302


def test_all_failures():
    """Test display of all failed tests"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/all-fail', '/?p=all'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'All test failures for build on 2020-01-01' in rv.data
            assert b'em-goodtest' not in rv.data
            assert b'em-badtest' in rv.data
            assert b'em-newbadtest' in rv.data
            assert b'em-longtest' not in rv.data


def test_new_failures():
    """Test display of new failed tests"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/new-fail', '/?p=new'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'New test failures for build on 2020-01-01' in rv.data
            assert b'em-goodtest' not in rv.data
            assert b'em-badtest' not in rv.data
            assert b'em-newbadtest' in rv.data
            assert b'em-longtest' not in rv.data


def test_long_tests():
    """Test display of new failed tests"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/long', '/?p=long'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Long-running tests for build on 2020-01-01' in rv.data
            assert b'em-goodtest' not in rv.data
            assert b'em-badtest' not in rv.data
            assert b'em-newbadtest' not in rv.data
            assert b'em-longtest' in rv.data


def test_platform_component_tests():
    """Test display of tests for a given platform and component"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/3/comp/5', '/?p=compplattest&plat=3&comp=5'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'IMP.em test results for build on 2020-01-01' in rv.data
            assert b'Coverage build' in rv.data
            assert b'em-goodtest' in rv.data
            assert b'em-badtest' in rv.data
            assert b'em-newbadtest' in rv.data
            assert b'em-longtest' in rv.data


def test_one_test():
    """Test display of a single test"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/3/test/100', '/?p=results&plat=3&test=100'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Test results, 2020-01-01, develop testrev' in rv.data
            assert b'Previously failed on' in rv.data
            assert b'em-longtest' in rv.data


def test_runtime():
    """Test display of test runtime"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/test/100/runtime', '/?p=runtime&test=100'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Test runtime, 2020-01-01, develop testrev' in rv.data
            assert b'Runtimes on each platform are shown for this' in rv.data


def test_benchmark_default_platform():
    """Test display of all benchmarks for the default platform"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/benchmark', '/?p=bench'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Benchmarks for build on 2020-01-01, develop' in rv.data
            assert b'Coverage build' in rv.data
            assert b'benchmark_load' in rv.data


def test_benchmark_platform():
    """Test display of all benchmarks for the given platform"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/3/benchmark', '/?p=bench&plat=3'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Benchmarks for build on 2020-01-01, develop' in rv.data
            assert b'Coverage build' in rv.data
            assert b'benchmark_load' in rv.data


def test_benchmark_bad_platform():
    """Test display of all benchmarks for the given bad platform"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/999/benchmark', '/?p=bench&plat=999'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'No benchmarks for this platform' in rv.data


def test_benchmark_file():
    """Test display of a single benchmark file"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/platform/3/benchmark/29', '/?p=bench&plat=3&bench=29'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'File benchmarks for build on 2020-01-01' in rv.data
            assert b'file <b>benchmark_load</b> in <b>IMP.em</b>' in rv.data


def test_doc_summary_no_results_date():
    """Test doc summary page for a date with no results"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/doc?date=29900101', '/?p=doc&date=29900101'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Doc summary for build on 2990-01-01' in rv.data
            assert b'No information available for this build' in rv.data


def test_doc_summary_ancient_date():
    """Test doc summary page for too old a date"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/doc?date=19900101', '/?p=doc&date=19900101'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'for this date is no longer available' in rv.data


def test_doc_summary():
    """Test doc summary page"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        for url in ('/doc', '/?p=doc'):
            rv = c.get(url)
            assert rv.status_code == 200
            assert b'Doc summary for build on 2020-01-01' in rv.data
            assert b'broken link 1' in rv.data
            assert b'broken link 2' in rv.data


def test_branch_routes():
    """Test routes that include a branch name"""
    routes = (('/', b'Summary for build on'),
              ('/platform/3', b'Platform: Coverage'),
              ('/comp/5', b'All IMP.em test results for build'),
              ('/all-fail', b'All test failures for build on'),
              ('/new-fail', b'New test failures for build on'),
              ('/long', b'Long-running tests for build on'),
              ('/platform/3/comp/5', b'IMP.em test results for build on'),
              ('/platform/3/test/100', b'Test results, 2020-01-01'),
              ('/test/100/runtime', b'Test runtime, 2020-01-01'),
              ('/platform/3/benchmark/29', b'File benchmarks for build on'),
              ('/platform/3/benchmark', b'Benchmarks for build on'),
              ('/benchmark', b'Benchmarks for build on'),
              ('/doc', b'Doc summary for build on'))
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        utils.set_up_branch_tables(results.get_db(), 'main')
        utils.set_up_branch_tables(results.get_db(), 'release/2.26.0')
        c = results.app.test_client()
        for branch in ('develop', 'main', 'release/2.26.0'):
            for route, title in routes:
                rv = c.get('/branch/' + branch + route)
                assert rv.status_code == 200
                assert title in rv.data
                selected = ('<option selected="selected">Branch: %s</option>'
                            % branch)
                assert selected.encode() in rv.data
                # Same page should be shown using the old URL parameter
                old_rv = c.get(route + '?branch=' + branch)
                assert old_rv.status_code == 200
                assert old_rv.data == rv.data
            rv = c.get('/branch/' + branch + '/badge.svg')
            assert rv.status_code == 302
            assert 'img.shields.io' in rv.headers['Location']


def test_branch_default():
    """Test that routes without a branch use the develop branch"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        c = results.app.test_client()
        rv = c.get('/all-fail')
        assert rv.status_code == 200
        assert rv.data == c.get('/branch/develop/all-fail').data


def test_branch_links():
    """Test that links in branch pages use the new-style routes"""
    with results.app.app_context():
        utils.set_up_database(results.get_db())
        utils.set_up_branch_tables(results.get_db(), 'release/2.26.0')
        c = results.app.test_client()
        rv = c.get('/branch/release/2.26.0/all-fail')
        assert b'href="/branch/release/2.26.0/new-fail"' in rv.data
        assert b'href="/branch/release/2.26.0/"' in rv.data
        assert b"'/all-fail', '/branch/main/all-fail'" in rv.data
        assert b'branch=' not in rv.data


def test_branch_no_trailing_slash():
    """Test redirect to the branch summary page"""
    with results.app.app_context():
        c = results.app.test_client()
        for branch in ('main', 'release/2.26.0'):
            rv = c.get('/branch/' + branch)
            assert rv.status_code == 308
            assert rv.headers['Location'].endswith('/branch/' + branch + '/')


def test_branch_unknown():
    """Test routes with an unknown branch name"""
    with results.app.app_context():
        c = results.app.test_client()
        for url in ('/branch/garbage/', '/branch/garbage/all-fail',
                    '/branch/release/all-fail',
                    '/branch/release/2x26.0/all-fail',
                    '/branch/release/2.26.0/garbage'):
            rv = c.get(url)
            assert rv.status_code == 404
