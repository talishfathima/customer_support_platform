import json
from shared.database.session import get_connection

HEARTBEAT_TIMEOUT_SECONDS = 60


def register_agent(name, url, description, skills):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO agent_cards (name, url, description, skills, status, registered_at, last_heartbeat)
               VALUES (%s, %s, %s, %s, 'active', NOW(), NOW())
               ON CONFLICT (name) DO UPDATE SET
                 url = EXCLUDED.url,
                 description = EXCLUDED.description,
                 skills = EXCLUDED.skills,
                 status = 'active',
                 last_heartbeat = NOW()""",
            (name, url, description, json.dumps(skills)),
        )
        conn.commit()
    finally:
        conn.close()


def heartbeat_agent(name):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE agent_cards SET last_heartbeat = NOW(), status = 'active' WHERE name = %s",
            (name,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def deregister_agent(name):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE agent_cards SET status = 'inactive' WHERE name = %s",
            (name,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_active_agents():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """SELECT name, url, description, skills
               FROM agent_cards
               WHERE status = 'active'
                 AND last_heartbeat > NOW() - INTERVAL '%s seconds'""" % HEARTBEAT_TIMEOUT_SECONDS,
        )
        rows = cur.fetchall()
        agents = {}
        for row in rows:
            skills = row[3]
            if isinstance(skills, str):
                skills = json.loads(skills)
            agents[row[0]] = {
                "url": row[1],
                "description": row[2] or "",
                "skills": skills or [],
            }
        return agents
    finally:
        conn.close()


def prune_stale_agents():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """UPDATE agent_cards SET status = 'inactive'
               WHERE status = 'active'
                 AND last_heartbeat < NOW() - INTERVAL '%s seconds'""" % HEARTBEAT_TIMEOUT_SECONDS,
        )
        conn.commit()
    finally:
        conn.close()
