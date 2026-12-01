\getenv app_password APP_DB_PASSWORD

CREATE ROLE formflow_user
LOGIN PASSWORD :'app_password';

GRANT CONNECT ON DATABASE formflow TO formflow_user;

GRANT USAGE ON SCHEMA public TO formflow_user;

GRANT SELECT, INSERT ON TABLE submissions TO formflow_user;

GRANT USAGE, SELECT ON SEQUENCE submissions_id_seq TO formflow_user;