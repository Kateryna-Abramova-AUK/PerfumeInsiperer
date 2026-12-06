package com.scentmood;

import java.util.List;
import java.util.UUID;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
class PostgresShortlistRepository implements ShortlistRepository {
    private final JdbcClient jdbc;

    PostgresShortlistRepository(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public List<Fragrance> saved(UUID visitor) {
        // One joined query: newest save first, inactive fragrances stay stored but hidden.
        return jdbc.sql("""
            SELECT f.id, f.name, f.brand, f.notes, f.accords, f.moods,
                   f.family, f.seasons, f.times, f.source_url
            FROM shortlist_item s
            JOIN fragrance f ON f.id = s.fragrance_id
            WHERE s.visitor_id = :visitor AND f.active = true
            ORDER BY s.saved_at DESC, s.fragrance_id
            """).param("visitor", visitor).query(FragranceCatalog::mapFragrance).list();
    }

    @Override
    public void save(UUID visitor, String id) {
        jdbc.sql("""
            INSERT INTO shortlist_item (visitor_id, fragrance_id)
            VALUES (:visitor, :id) ON CONFLICT (visitor_id, fragrance_id) DO NOTHING
            """).param("visitor", visitor).param("id", id).update();
    }

    @Override
    public void remove(UUID visitor, String id) {
        jdbc.sql("DELETE FROM shortlist_item WHERE visitor_id = :visitor AND fragrance_id = :id")
            .param("visitor", visitor).param("id", id).update();
    }

    @Override
    public boolean healthy() {
        return jdbc.sql("SELECT 1").query(Integer.class).single() == 1;
    }
}
