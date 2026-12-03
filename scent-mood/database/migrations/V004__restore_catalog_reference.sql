ALTER TABLE shortlist_item
ADD CONSTRAINT shortlist_item_fragrance_id_fkey
FOREIGN KEY (fragrance_id)
REFERENCES fragrance(id);
