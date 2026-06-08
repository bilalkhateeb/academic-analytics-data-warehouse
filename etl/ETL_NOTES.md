# ETL Notes

These Python scripts show the main ETL work used during the project. They read the
OpenRefine-cleaned Excel files, reshape the data into dimensions and fact tables, and prepare CSV files for loading into PostgreSQL.

The final warehouse was completed in PostgreSQL using pgAdmin4. Some final details, such as
database keys, constraints, and the exported warehouse CSVs, come from the loaded PostgreSQL
database rather than only from rerunning these scripts.

For the final project outputs, use:

- `sql/students_dw.sql`
- `data/warehouse_export/`
- `powerbi/visualization.pbix`
