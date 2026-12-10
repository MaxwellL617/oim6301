import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    from pathlib import Path

    database = mo.notebook_dir() / "database.duckdb"

    def ask(sql):
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return ask, database, mo


@app.cell
def _(ask):
    ask
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Prediction
    ###

    Based on the build.py file and how many items were in each of the tables I know that for question 6 there are a total of 15 projects with 292 tasks and 192 expenses. I would expect that I would need to join the tables together so that I can summarize the project data by expenses and tasks. If there are projects with no expenses and no tasks I might expect that that project might now show up depening on the type of join I do but assuming every project has at least one task or exense then I would expect to see all 1 projects with summarized data for expenses and tasks. I am going to group by project otherwise I would expect t o see 292 + 192 rows if I joined tasks and expenses without aggregating first.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## The Questions

    1. Each project's expenses against its budget, and the share of the budget spent, the largest share first.
    2. The tasks past their due date and not completed, with the project's name and the name of the person assigned. (three tables or more)
    3. Each person's hours a week across all active projects, and the people above 40.
    4. Expenses by category over the last 90 days, keeping only the categories whose total is above the average of the category totals.
    5. The projects with no expenses at all.
    6. One row per project with its number of tasks and its total expenses, each checked against counting it on its own. (three tables or more)
    7. Every task checked against the rule that its assignee works on its project, and a list of any that break it. (three tables or more) (checks a rule)
    8. For each manager, how many people report to them directly, and the hours a week those people have committed across all projects. (three tables or more)

    My questions
    1. What is the average lateness on a project, and which projects exceeded that amount and by how much
    2. What is the average project length, how many employees are assigned to it, and how many hours were spent on that project
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 1: Each project's expenses against its budget, and the share of the budget spent, the largest share first.
    """)
    return


@app.cell
def _(ask):
    ask("""
    SELECT 
        name, 
        budget, 
        SUM(amount) AS total_expenses,
        ROUND(SUM(amount) / budget * 100, 2) AS share_of_budget
    FROM projects
    JOIN expenses USING (project_id)
    GROUP BY name, budget
    ORDER BY share_of_budget DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Above is each project and its budget as well as the actual expenses and its share of its budget. The table is organized by the distinct name of each project. The level of detail is simply the project name itself.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 2 The tasks past their due date and not completed, with the project's name and the name of the person assigned. (three tables or more)
    """)
    return


@app.cell
def _(ask):
    ask("""
    SELECT
        p.last_name,
        pr.name AS project_name,
        t.description AS task_description,
        t.due_date,
        t.completed_date,
        DATEDIFF('day', t.due_date, CURRENT_DATE) AS days_overdue
    FROM people p
    JOIN project_members pm
        ON p.person_id = pm.person_id
    JOIN projects pr
        ON pm.project_id = pr.project_id
    JOIN tasks t
        ON pr.project_id = t.project_id
    WHERE
        t.due_date < CURRENT_DATE
        AND t.completed_date IS NULL
    ORDER BY
        t.due_date ASC;
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query identifies all tasks that have passed their due date but have not yet been completed. It combines four tables: People, Project Members, Projects, and Tasks. These tables are joined using their respective person and project IDs to connect each employee to their assigned projects and the tasks associated with those projects. The purpose of this query is to help identify outstanding project responsibilities, determine which employees are assigned to them, and assess how long tasks have remained incomplete. This can help project managers identify potential delays and determine where additional attention or resources may be needed.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 3 Each person's hours a week across all active projects, and the people above 40.
    """)
    return


@app.cell
def _(ask):
    ask("""SELECT first_name ||' '|| last_name as full_name,name,hours_per_week
    from people
    JOIN project_members using(person_id)
    JOIN projects using(project_id)
    where hours_per_week > 40
    group by full_name, name, hours_per_week
    order by full_name""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query identifies employees who are assigned more than 40 hours per week to an individual project. It joins the People, Project Members, and Projects tables to retrieve each employee's full name, the project they are assigned to, and their allocated weekly hours. The WHERE clause filters the results to include only project assignments exceeding 40 hours per week, while the ORDER BY clause organizes the results alphabetically by employee name. The query returned no results, which likely indicates that no individual project assignments in the dataset exceed 40 hours per week.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 4 Expenses by category over the last 90 days, keeping only the categories whose total is above the average of the category totals
    """)
    return


@app.cell
def _(ask):
    ask("""SELECT category,round(sum(amount), 2) as total_expenses
    FROM expenses
    WHERE expense_date >= date '2026-11-07' - interval '90' DAY
    GROUP BY category
    HAVING SUM(amount) > (
        SELECT AVG(cat_total)
        FROM (
            SELECT SUM(amount) AS cat_total
            FROM expenses
            WHERE expense_date >= DATE '2026-11-07' - INTERVAL '90' DAY
            GROUP BY category
        )
    )
    ORDER BY total_expenses DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query analyzes expenses from the past 90 days and identifies spending categories with totals above the average across all categories. It uses the Expenses table and groups individual transactions by category using the GROUP BY clause. The SUM() function calculates the total expenses for each category, while ROUND() formats the totals to two decimal places. The query also uses a nested subquery to calculate the average of all category expense totals. The inner subquery first groups expenses by category and calculates the total spending within each category.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 5: The projects with no expenses at all.
    """)
    return


@app.cell
def _(ask):
    ask("""select name
    from projects
    left join expenses using(project_id)
    WHERE amount IS NULL""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query identifies projects that have no associated expenses by combining the Projects and Expenses tables using a left join. The left join retains all projects, including those without matching expense records. The where clause filters the results by selecting only records where the expense project_id is NULL, indicating that no matching expense exists. The resulting table displays the names of projects that have not recorded any expenses, with each row representing one project.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 6

    One row per project with its number of tasks and its total expenses, each checked against counting it on its own. (three tables or more)
    """)
    return


@app.cell
def _(ask):
    ask("""
    SELECT
        p.name AS project_name,
        p.project_id,
        COALESCE(t.task_count, 0) AS task_count,
        COALESCE(e.total_expenses, 0) AS total_expenses
    FROM projects p
    LEFT JOIN (
        SELECT project_id, COUNT(*) AS task_count
        FROM tasks
        GROUP BY project_id
    ) t USING (project_id)
    LEFT JOIN (
        SELECT project_id, ROUND(SUM(amount), 2) AS total_expenses
        FROM expenses
        GROUP BY project_id
    ) e USING (project_id)
    ORDER BY p.project_id;
    """)
    return


@app.cell
def _(ask):
    # task count on its own
    ask("""
    SELECT project_id, COUNT(*) AS task_count
    FROM tasks
    GROUP BY project_id
    """)
    return


@app.cell
def _(ask):
    # expense total on its own
    ask("""
    SELECT project_id, ROUND(SUM(amount), 2) AS total_expenses
    FROM expenses
    GROUP BY project_id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query summarizes project activity by displaying each project's name, project ID, total number of tasks, and total expenses. It uses three tables: Projects, Tasks, and Expenses. Two subqueries independently aggregate the task counts and expense totals by project ID before joining them to the Projects table. This prevents duplicate records from multiplying task counts or expense totals when joining the tables. LEFT JOIN ensures that all projects are included, even if they have no associated tasks or expenses, while COALESCE replaces missing values with zero. The resulting table is organized at the project level, with one row per project. The results can be independently verified by comparing the task counts and expense totals against separate queries on their respective tables.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 7

    Every task checked against the rule that its assignee works on its project, and a list of any that break it. (three tables or more) (checks a rule)
    """)
    return


@app.cell
def _(ask):
    ask("""

    SELECT
        t.task_id,
        t.description AS task_description,
        pr.name AS project_name,
        p.last_name AS assignee,
        t.assigned_to
    FROM tasks t
    JOIN projects pr
        ON t.project_id = pr.project_id
    JOIN people p
        ON t.assigned_to = p.person_id
    LEFT JOIN project_members pm
        ON t.assigned_to = pm.person_id
        AND t.project_id = pm.project_id
    WHERE pm.person_id IS NULL
    ORDER BY t.task_id;

    """)
    return


@app.cell
def _(ask):
    ask("""select name, task_id, description, assigned_to, last_name, person_id
    from projects 
    join tasks using (project_id)
    join people on (assigned_to = person_id)
    group by name, task_id, description, assigned_to, last_name, person_id""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query checks whether employees assigned to tasks are also members of the projects associated with those tasks. It combines four tables: Tasks, Projects, People, and Project Members. The left join compares the assigned employee's person ID and the task's project ID against the project membership records. The where clause filters for records where no matching project membership exists, identifying potential violations of the assignment rule. The results are organized at the individual task level, with each row representing a task assigned to someone who is not listed as a member of that project. The query returned two potential violations, Task 283 and Task 285, which can be reviewed to determine whether the assignments are incorrect.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Question 8

    For each manager, how many people report to them directly, and the hours a week those people have committed across all projects. (three tables or more)
    """)
    return


@app.cell
def _(ask):
    ask("""

    SELECT
        managers.first_name || ' ' || managers.last_name AS manager_name,
        COUNT(DISTINCT reports.person_id) AS direct_reports,
        SUM(pm.hours_per_week) AS total_hours_per_week
    FROM people AS reports
    JOIN people AS managers
        ON reports.manager_id = managers.person_id
    LEFT JOIN project_members AS pm
        ON reports.person_id = pm.person_id
    GROUP BY
        managers.person_id,
        managers.first_name,
        managers.last_name
    ORDER BY manager_name;

    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    This query calculates the number of direct reports under each manager and the combined weekly project hours committed by those employees. It uses the People table twice, once to identify employees and again to identify their managers, and joins Project Members to retrieve project hour commitments. The count(distinct) function ensures each direct report is counted only once, while sum() calculates their combined weekly hours across all projects. The group by clause organizes the results by manager, and order by sorts managers alphabetically. Each row represents one manager, showing their number of direct reports and the total weekly hours those employees have committed to projects.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    My Questions

    What is the average lateness on a project, and which projects exceeded that amount and by how much

    What is the average project length, how many employees are assigned to it, and how many hours were spent on that project
    """)
    return


@app.cell
def _(ask):
    ask("""

    SELECT
        ROUND(AVG(DATEDIFF('day', due_date, completed_date)), 1)
            AS avg_days_late
    FROM tasks
    WHERE completed_date IS NOT NULL
      AND completed_date > due_date;

    """)
    return


@app.cell
def _(ask):
    ask("""
    WITH project_lateness AS (
        SELECT
            project_id,
            AVG(DATEDIFF('day', due_date, completed_date)) AS avg_lateness
        FROM tasks
        WHERE completed_date IS NOT NULL
          AND completed_date > due_date
        GROUP BY project_id
    ),
    overall_average AS (
        SELECT AVG(DATEDIFF('day', due_date, completed_date)) AS avg_lateness
        FROM tasks
        WHERE completed_date IS NOT NULL
          AND completed_date > due_date
    )
    SELECT
        p.name AS project_name,
        ROUND(pl.avg_lateness, 1) AS avg_days_late,
        ROUND(oa.avg_lateness, 1) AS overall_average,
        ROUND(pl.avg_lateness - oa.avg_lateness, 1) AS days_above_average
    FROM projects p
    JOIN project_lateness pl USING (project_id)
    CROSS JOIN overall_average oa
    WHERE pl.avg_lateness > oa.avg_lateness
    ORDER BY days_above_average DESC;
    """)
    return


@app.cell
def _(ask):
    ask("""
    SELECT
        p.project_id,
        p.name AS project_name,
        SUM(pm.hours_per_week) AS total_weekly_hours,
        COUNT(DISTINCT pm.person_id) AS assigned_employees,
        ROUND(
            SUM(pm.hours_per_week) /
            COUNT(DISTINCT pm.person_id), 2
        ) AS avg_hours_per_employee
    FROM projects p
    JOIN project_members pm USING (project_id)
    GROUP BY p.project_id, p.name
    ORDER BY total_weekly_hours DESC;
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The first analysis compares task completion dates against their respective due dates to calculate average lateness for each project. It then compares each project's average lateness against the overall average and identifies projects exceeding that amount.

    The second query summarizes project resource allocation by calculating the total weekly hours committed, the number of unique employees assigned, and the average weekly hours per employee. It groups the results by project and sorts them by total weekly hours in descending order. These results help compare project workloads and employee resource allocation.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##How I know These Numbers Are Right
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    For Question 6, I independently calculated the number of tasks and the total expenses for each project using separate queries. I then compared those results against the original query that combined the task and expense data. Initially, the results did not match because I was organizing the verification queries by project ID while organizing the original query by project name. After aligning the results by project ID, I was able to confirm that the task counts and expense totals matched. This helped verify that the aggregation in my original query was accurate and that joining the tables was not duplicating the counts or expense amounts.

    For my own questions, I also used separate calculations to verify the results before incorporating them into more complicated queries. For example, I calculated the average project length independently before using that value as a comparison in another query. This allowed me to establish the overall average first and then compare individual projects against it. Separating these calculations made the queries easier to understand, test, and troubleshoot rather than trying to perform every calculation in one large query.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Working With the Agent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    For question 1 I worked with the agent on a query where the result resulted in prject names repeating itself with this original query:

    SELECT name, budget, sum(amount) AS total_expenses, (amount/budget)*100 AS share_of_budget
    FROM projects
    inner join expenses using(project_id)
    GROUP BY name, budget, share_of_budget
    ORDER BY share_of_budget DESC

    I then asked the agent to adapt the query so that the project names would not be repeated and to round the share of budget to two decimal places and the resulting query was this:

    SELECT name,  budget,  SUM(amount) AS total_expenses, ROUND(SUM(amount) / budget * 100, 2) AS share_of_budget
    FROM projects
    JOIN expenses USING (project_id)
    GROUP BY name, budget
    ORDER BY share_of_budget DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Reading It Back
    """)
    return


@app.cell
def _(ask):
    ask("""SELECT name, project_id, count(distinct task_id) as task_count, round(sum( distinct amount),2) as total_expenses
    from projects
    join tasks using (project_id)
    join expenses using(project_id)
    group by name, project_id
    order by project_id asc""")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    When reading my prediction for Question 6, I think I was mostly correct. The query did what I expected by grouping the task count and total expenses by project. However, I did not initially account for how the inner joins would affect the results. There are 15 projects in the Projects table, but only 14 appear in my final results because one project does not have a matching record in the Expenses table. Since I used an inner join, projects without matching records in either the Tasks or Expenses table are excluded from the final result. This explains why the query returns fewer rows than the total number of projects.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Going Further
    """)
    return


@app.cell
def _(ask):
    import polars as pl
    import matplotlib.pyplot as plt

    result = ask("""
    SELECT 
        name,
        ROUND(SUM(amount) / budget * 100, 2) AS share_of_budget
    FROM projects
    JOIN expenses USING (project_id)
    GROUP BY name, budget
    ORDER BY share_of_budget DESC
    """)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(result["name"], result["share_of_budget"])
    ax.set_xlabel("% of Budget Spent")
    ax.set_ylabel("Project")
    ax.set_title("Expenses as a Share of Budget by Project")
    ax.axvline(x=100, color="red", linestyle="--", label="Budget limit")
    ax.legend()
    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    I though I would revisit question one and ask the ai agent to chart the projects that exceeded their limit by a percentage. It took the liberty of adding a threshold line in the middle to deonte what 100% of budget is but it is mainly a function of the second part of question one to ask which projects exceedd their budget or met their budget by what percentage and this just graphs it so you can visualize it.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Time Spent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    7 -hours
    """)
    return


@app.cell
def _(ask):
    ask("""SELECT count(*) FROM tasks""")
    return


@app.cell
def _(ask):
    ask("SELECT COUNT(*) FROM people")
    return


@app.cell
def _(database):
    print(database)
    return


@app.cell
def _(ask):
    ask("SHOW TABLES")
    return


@app.cell
def _(ask):
    ask("SELECT * FROM people LIMIT 3")
    return


if __name__ == "__main__":
    app.run()
