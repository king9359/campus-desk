"""PostgreSQL operations for the shared board. SQLite still lives in board.py."""
import psycopg


def query(url, sql, values, read=False):
    # The context manager commits on success and closes the connection.
    # A new connection per action also works after a sleeping host wakes up.
    with psycopg.connect(url, connect_timeout=12, prepare_threshold=None) as db:
        cursor = db.execute(sql, values)
        if read:
            return cursor.fetchall()
        return cursor.rowcount


def add(url, kind, item, place):
    return query(url, """
        INSERT INTO public.campus_reports (kind, item, place)
        VALUES (%s, %s, %s)
    """, (kind, item.strip(), place))


def search(url, term, kind, resolved):
    # strpos searches literally, including a user-entered percent sign.
    return query(url, """
        SELECT id, kind, item, place FROM public.campus_reports
        WHERE resolved = %s
          AND (%s::text = 'All' OR kind = %s)
          AND strpos(lower(item), lower(%s)) > 0
        ORDER BY id DESC
    """, (resolved, kind, kind, term.strip()), read=True)


def set_status(url, report_id, resolved):
    return query(url, """
        UPDATE public.campus_reports SET resolved = %s
        WHERE id = %s AND resolved <> %s
    """, (resolved, report_id, resolved))


def remove(url, report_id):
    return query(url, """
        DELETE FROM public.campus_reports WHERE id = %s AND resolved = 1
    """, (report_id,))
