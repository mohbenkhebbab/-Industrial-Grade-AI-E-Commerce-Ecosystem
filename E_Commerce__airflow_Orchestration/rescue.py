import os
path = r'C:\4_ERP_BI\Semestre_2\E-commerce\Esprit_PI_ERPBI_6_2025_2026_E_Commerce\E_Commerce__airflow_Orchestration\talend_jobs\job_Master_FACT\src\main\java\el_si_sa_artisanat\fact_activite_0_1\FACT_ACTIVITE.java'
bak_path = path + '.bak'

with open(bak_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    if 'java.sql.Statement stmt_tDBInput_4 = conn_tDBInput_4.createStatement();' in line:
        new_lines.append('            if (conn_tDBInput_4 == null) {\n')
        new_lines.append('                try {\n')
        new_lines.append('                    String u_fs = "jdbc:jtds:sqlserver://localhost:1433;databaseName=DWH_Artisanat;instance=MSSQLSERVER03;useUnicode=true;characterEncoding=UTF-8";\n')
        new_lines.append('                    String usr_fs = "sa3";\n')
        new_lines.append('                    String p_fs = routines.system.PasswordEncryptUtil.decryptPassword("enc:routine.encryption.key.v1:lr4zs0wQjJF+pQwl1a776FNyFH+FC25jri1MF5gF8jBnSg==");\n')
        new_lines.append('                    java.lang.Class.forName("net.sourceforge.jtds.jdbc.Driver");\n')
        new_lines.append('                    conn_tDBInput_4 = java.sql.DriverManager.getConnection(u_fs, usr_fs, p_fs);\n')
        new_lines.append('                    conn_tDBInput_4.setAutoCommit(false);\n')
        new_lines.append('                    globalMap.put("conn_tDBConnection_1", conn_tDBInput_4);\n')
        new_lines.append('                    System.out.println("Antigravity: Failsafe connection stabilized (UTF8).");\n')
        new_lines.append('                } catch (Exception e_fs) { System.err.println("FS Error: " + e_fs.getMessage()); }\n')
        new_lines.append('            }\n')
    new_lines.append(line)

with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Rescue Patch Applied via Python successfully.")
