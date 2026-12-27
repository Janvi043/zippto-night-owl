import pathlib, duckdb, requests, streamlit as st

st.title("Ask the data")
try:
    key = st.secrets["GEMINI_API_KEY"]
except Exception:
    key = st.text_input("Gemini API key (free)", type="password")
q = st.text_input("Question", placeholder="Night margin per order by city since launch?")

if key and q:
    con = duckdb.connect()
    path = pathlib.Path(__file__).parent.parent / "orders.parquet"
    con.execute(f"CREATE TABLE orders AS SELECT * FROM '{path.as_posix()}'")
    con.execute("SET enable_external_access=false")
    schema = con.execute("DESCRIBE orders").df()[["column_name", "column_type"]].to_string(index=False)
    system = ("Return one DuckDB SELECT statement only, no markdown. Table orders:\n" + schema +
              "\nNight = is_night. Use since_launch for questions about the period since launch. "
              "cm = contribution margin per order. grp = experiment group. Each row is a delivered order.")
    try:
        r = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
            headers={"x-goog-api-key": key}, timeout=60,
            json={"systemInstruction": {"parts": [{"text": system}]},
                  "contents": [{"role": "user", "parts": [{"text": q}]}]})
        r.raise_for_status()
        parts = r.json()["candidates"][0]["content"]["parts"]
        sql = "".join(p.get("text", "") for p in parts).strip().strip("`").removeprefix("sql").strip()
        st.code(sql, language="sql")
        if not sql.lower().startswith(("select", "with")):
            st.error("Only read-only queries are run.")
        else:
            st.dataframe(con.execute(sql).df())
    except Exception as e:
        st.error(f"Could not answer: {e}")