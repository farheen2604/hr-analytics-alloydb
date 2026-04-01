from flask import Flask, request, jsonify, render_template_string
import sqlalchemy
from sqlalchemy import text
import os

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")
engine = sqlalchemy.create_engine(DATABASE_URL)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>HR Analytics — AlloyDB AI</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; background: #f5f5f5; }
        h1 { color: #1a73e8; }
        .query-btn { background: #1a73e8; color: white; border: none; padding: 10px 20px; margin: 5px; border-radius: 5px; cursor: pointer; font-size: 14px; }
        .query-btn:hover { background: #1558b0; }
        table { width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        th { background: #1a73e8; color: white; padding: 12px; text-align: left; }
        td { padding: 10px 12px; border-bottom: 1px solid #eee; }
        tr:hover { background: #f8f9ff; }
        .result-box { margin-top: 20px; }
        .nl-query { background: white; padding: 15px; border-radius: 8px; margin: 10px 0; border-left: 4px solid #1a73e8; }
        .section { background: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    </style>
</head>
<body>
    <h1>HR Employee Analytics — AlloyDB AI</h1>
    <p>Natural language queries powered by AlloyDB AI + Gemini</p>

    <div class="section">
        <h2>Select a Natural Language Query</h2>
        <button class="query-btn" onclick="runQuery('top_paid')">Who are the top 5 highest paid employees?</button>
        <button class="query-btn" onclick="runQuery('semantic')">Find senior engineers with high performance in Bangalore</button>
        <button class="query-btn" onclick="runQuery('leadership')">Show all leadership and senior roles</button>
        <button class="query-btn" onclick="runQuery('department')">Which department has highest average salary?</button>
        <button class="query-btn" onclick="runQuery('all')">Show all employees</button>
    </div>

    <div class="result-box" id="result"></div>

    <script>
        async function runQuery(type) {
            document.getElementById('result').innerHTML = '<p>Running query...</p>';
            const res = await fetch('/query?type=' + type);
            const data = await res.json();
            if (data.error) {
                document.getElementById('result').innerHTML = '<p style="color:red">Error: ' + data.error + '</p>';
                return;
            }
            let html = '<div class="section">';
            html += '<div class="nl-query"><b>Natural Language Query:</b> ' + data.nl_query + '</div>';
            html += '<div class="nl-query"><b>SQL Executed:</b><br><code>' + data.sql + '</code></div>';
            if (data.results.length === 0) {
                html += '<p>No results found.</p>';
            } else {
                html += '<table><tr>';
                Object.keys(data.results[0]).forEach(k => html += '<th>' + k + '</th>');
                html += '</tr>';
                data.results.forEach(row => {
                    html += '<tr>';
                    Object.values(row).forEach(v => html += '<td>' + v + '</td>');
                    html += '</tr>';
                });
                html += '</table>';
            }
            html += '</div>';
            document.getElementById('result').innerHTML = html;
        }
    </script>
</body>
</html>
"""

QUERIES = {
    "top_paid": {
        "nl_query": "Who are the top 5 highest paid employees?",
        "sql": "SELECT name, department, role, salary, performance_score FROM employees ORDER BY salary DESC LIMIT 5"
    },
    "semantic": {
        "nl_query": "Find senior engineers with high performance in Bangalore",
        "sql": """SELECT name, department, role, salary, performance_score,
                  ROUND((1 - (emp_vector <=> embedding('text-embedding-005',
                  'senior engineer high performance Bangalore')::vector))::numeric, 4) AS similarity
                  FROM employees WHERE emp_vector IS NOT NULL
                  ORDER BY similarity DESC LIMIT 5"""
    },
    "leadership": {
        "nl_query": "Show all leadership and senior roles",
        "sql": """SELECT name, department, role, salary, performance_score
                  FROM employees
                  WHERE ai.if(
                    prompt => 'Is this role "' || role || '" a leadership or senior position?',
                    model_id => 'gemini-25-flash'
                  )
                  ORDER BY salary DESC"""
    },
    "department": {
        "nl_query": "Which department has the highest average salary?",
        "sql": """SELECT department,
                  ROUND(AVG(salary)::numeric, 2) AS avg_salary,
                  COUNT(*) AS total_employees
                  FROM employees
                  GROUP BY department
                  ORDER BY avg_salary DESC"""
    },
    "all": {
        "nl_query": "Show all employees",
        "sql": "SELECT name, department, role, salary, performance_score, location FROM employees ORDER BY name"
    }
}

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/query')
def query():
    query_type = request.args.get('type', 'all')
    if query_type not in QUERIES:
        return jsonify({"error": "Unknown query type"})
    q = QUERIES[query_type]
    try:
        with engine.connect() as conn:
            result = conn.execute(text(q["sql"]))
            rows = [dict(row._mapping) for row in result]
            return jsonify({
                "nl_query": q["nl_query"],
                "sql": q["sql"],
                "results": rows
            })
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
