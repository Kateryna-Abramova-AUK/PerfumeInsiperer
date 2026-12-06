package com.scentmood;

import java.sql.Array;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
class FragranceCatalog {

    private final JdbcClient jdbc;

    FragranceCatalog(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    List<Fragrance> all() {
        return jdbc.sql("""
            SELECT id, name, brand, notes, accords, moods,
                   family, seasons, times, source_url
            FROM fragrance
            WHERE active = true
            ORDER BY LOWER(name), id
            """)
            .query(FragranceCatalog::mapFragrance)
            .list();
    }

    Optional<Fragrance> find(String id) {
        return jdbc.sql("""
            SELECT id, name, brand, notes, accords, moods,
                   family, seasons, times, source_url
            FROM fragrance
            WHERE id = :id AND active = true
            """)
            .param("id", id)
            .query(FragranceCatalog::mapFragrance)
            .optional();
    }

    static Fragrance mapFragrance(ResultSet rs, int rowNum)
        throws SQLException {

        return new Fragrance(
            rs.getString("id"),
            rs.getString("name"),
            rs.getString("brand"),
            readArray(rs, "notes"),
            readArray(rs, "accords"),
            readArray(rs, "moods"),
            rs.getString("family"),
            readArray(rs, "seasons"),
            readArray(rs, "times"),
            rs.getString("source_url")
        );
    }

    private static List<String> readArray(ResultSet rs, String column)
        throws SQLException {

        Array array = rs.getArray(column);

        if (array == null) {
            return List.of();
        }

        try {
            return List.of((String[]) array.getArray());
        } finally {
            array.free();
        }
    }
}
