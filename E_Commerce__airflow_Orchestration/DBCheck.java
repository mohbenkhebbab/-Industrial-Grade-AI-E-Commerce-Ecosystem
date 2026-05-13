import java.sql.*;
public class DBCheck {
    public static void main(String[] args) throws Exception {
        String[] dbs = {"DWH_Artisanat", "Sa_ARTISANAT"};
        String url = "jdbc:jtds:sqlserver://localhost:1433;instance=MSSQLSERVER03";
        String user = "sa3";
        String pass = routines.system.PasswordEncryptUtil.decryptPassword("enc:routine.encryption.key.v1:lr4zs0wQjJF+pQwl1a776FNyFH+FC25jri1MF5gF8jBnSg==");
        Class.forName("net.sourceforge.jtds.jdbc.Driver");
        for (String db : dbs) {
            System.out.println("--- Checking DB: " + db + " ---");
            Connection conn = DriverManager.getConnection(url + ";databaseName=" + db, user, pass);
            DatabaseMetaData md = conn.getMetaData();
            ResultSet rs = md.getTables(null, null, "%Social%", null);
            while (rs.next()) {
                System.out.println("Found Table: " + rs.getString(3));
            }
            conn.close();
        }
    }
}
