import sqlite3, sys
for f in sys.argv[1:]:
    con = sqlite3.connect('file:%s?mode=ro' % f, uri=True)
    print('==', f.split('/')[-1])
    for name, sql in con.execute("select name, sql from sqlite_master where type='table'"):
        n = con.execute('select count(*) from "%s"' % name).fetchone()[0]
        cols = [r[1] for r in con.execute('pragma table_info("%s")' % name)]
        print('  table %s rows=%d cols=%s' % (name, n, cols))
    con.close()
