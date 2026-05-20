const CategoryTabs = ({ selected, onSelect }) => {
  return (
    <div className="category-tabs">
      {["praia", "cultura", "lazer", "nossos_passeios"].map((cat) => (
        <button
          key={cat}
          className={`tab-button ${selected === cat ? "active" : ""}`}
          onClick={() => onSelect(cat)}
        >
          {cat.toUpperCase().replace("_", " ")}
        </button>
      ))}
    </div>
  );
};

export default CategoryTabs;