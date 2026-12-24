import logging.handlers
import re
import MySQLdb
from flask import Flask, g, request
from werkzeug.routing import BaseConverter
from . import index

app = Flask(__name__, instance_relative_config=True)
app.config.from_pyfile('imp-results.cfg')


class BranchConverter(BaseConverter):
    """Match the name of any known IMP branch in a URL.
       Branch names can contain slashes (e.g. release/2.26.0). We match only
       known branches, rather than using Flask's 'path' converter, so that
       it is unambiguous where the branch name ends and the rest of the
       route begins."""
    regex = '|'.join(re.escape(b) for b in index.TestPage.all_branches)
    part_isolating = False


app.url_map.converters['branch'] = BranchConverter

if not app.debug and 'MAIL_SERVER' in app.config:
    mail_handler = logging.handlers.SMTPHandler(
        mailhost=(app.config['MAIL_SERVER'], app.config['MAIL_PORT']),
        fromaddr=app.config['FROM_ADDR'],
        toaddrs=app.config['ADMINS'], subject='IMP nightly build page error')
    mail_handler.setLevel(logging.ERROR)
    app.logger.addHandler(mail_handler)


def _connect_db():
    conn = MySQLdb.connect(host=app.config['HOST'], user=app.config['USER'],
                           passwd=app.config['PASSWORD'],
                           db=app.config['DATABASE'])
    return conn


def get_db():
    """Open a new database connection if necessary"""
    if not hasattr(g, 'db_conn'):
        g.db_conn = _connect_db()
    return g.db_conn


@app.teardown_appcontext
def close_db(error):
    if hasattr(g, 'db_conn'):
        g.db_conn.close()


def _get_arg_int(name):
    """Get a request argument as an integer, or None if not present"""
    if name not in request.args:
        return None
    try:
        return int(request.args.get(name))
    except ValueError:
        return 0


@app.url_value_preprocessor
def _get_url_branch(endpoint, values):
    """Extract any branch from the URL path, so that each view function
       doesn't need to handle it. It is used by index.TestPage."""
    g.url_branch = values.pop('branch', None) if values else None


def branch_route(rule):
    """Like app.route(), but also add the same route for a specific branch,
       e.g. /branch/main/all-fail as well as /all-fail. The route without
       a branch shows the develop branch (unless overridden by the older
       'branch' URL parameter)."""
    def decorator(func):
        app.add_url_rule(rule, view_func=func)
        app.add_url_rule('/branch/<branch:branch>' + rule, view_func=func)
        return func
    return decorator


# The old CGI script didn't use routing and worked entirely with
# request parameters. For compatibility, do the same thing here.
@branch_route('/')
def summary():
    p = index.TestPage(
        get_db(), app.config, test=_get_arg_int('test'),
        platform=_get_arg_int('plat'), component=_get_arg_int('comp'),
        bench=_get_arg_int('bench'), page=request.args.get('p', 'build'))
    return p.display()


@branch_route('/platform/<int:plat>')
def platform(plat):
    p = index.TestPage(get_db(), app.config, platform=plat,
                       page='platform')
    return p.display()


@branch_route('/comp/<int:comp>')
def component(comp):
    p = index.TestPage(get_db(), app.config, component=comp)
    return p.display()


@branch_route('/all-fail')
def all_failed_tests():
    p = index.TestPage(get_db(), app.config, page='all')
    return p.display()


@branch_route('/new-fail')
def new_failed_tests():
    p = index.TestPage(get_db(), app.config, page='new')
    return p.display()


@branch_route('/long')
def long_tests():
    p = index.TestPage(get_db(), app.config, page='long')
    return p.display()


@branch_route('/platform/<int:plat>/comp/<int:comp>')
def platform_component_tests(plat, comp):
    p = index.TestPage(get_db(), app.config, page='compplattest',
                       platform=plat, component=comp)
    return p.display()


@branch_route('/platform/<int:plat>/test/<int:test>')
def one_test(plat, test):
    p = index.TestPage(get_db(), app.config, page='results',
                       platform=plat, test=test)
    return p.display()


@branch_route('/test/<int:test>/runtime')
def test_runtime(test):
    p = index.TestPage(get_db(), app.config, page='runtime', test=test)
    return p.display()


@branch_route('/platform/<int:plat>/benchmark/<int:bench>')
def benchmark_file(plat, bench):
    p = index.TestPage(get_db(), app.config, page='benchfile',
                       platform=plat, bench=bench)
    return p.display()


@branch_route('/platform/<int:plat>/benchmark')
def benchmark_platform(plat):
    p = index.TestPage(get_db(), app.config, page='bench',
                       platform=plat)
    return p.display()


@branch_route('/benchmark')
def benchmark_default_platform():
    p = index.TestPage(get_db(), app.config, page='bench')
    return p.display()


@branch_route('/badge.svg')
def stat():
    p = index.TestPage(get_db(), app.config, page='stat')
    return p.display_build_status_badge()


@branch_route('/doc')
def doc():
    p = index.TestPage(get_db(), app.config, page='doc')
    return p.display()
