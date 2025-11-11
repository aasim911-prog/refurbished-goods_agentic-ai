import ApiService from "../services/apiService.js";

const productList = document.getElementById("product-list");
const filterSelect = document.getElementById("availabilityFilter");

// Modal elements
const addBtn = document.getElementById("addProductBtn");
const modal = document.getElementById("productModal");
const closeBtn = document.querySelector(".close-btn");
const productForm = document.getElementById("productForm");

let currentMode = "create"; // "create" | "update"
let editingProductId = null;

// -------------------- LOAD PRODUCTS --------------------
async function loadProducts() {
    try {
        const products = await ApiService.get("/products/");
        renderProducts(products);

        filterSelect.addEventListener("change", () => {
            const filtered = applyFilter(products);
            renderProducts(filtered);
        });
    } catch (error) {
        console.error("Error loading products:", error);
        productList.innerHTML = `<p style="color:red;text-align:center;">Failed to load products.</p>`;
    }
}

// -------------------- RENDER PRODUCTS --------------------
function renderProducts(products) {
    productList.innerHTML = "";

    if (!products.length) {
        productList.innerHTML = `<p style="text-align:center;">No products available.</p>`;
        return;
    }

    products.forEach((p) => {
        const card = document.createElement("div");
        card.classList.add("product-card");

        const availabilityText = p.is_available === "true" ? "In Stock" : "Out of Stock";
        const availabilityClass = p.is_available === "true" ? "discount" : "unavailable";

        card.innerHTML = `
            <h3>${p.name}</h3>
            <p><strong>Brand:</strong> ${p.brand}</p>
            <p><strong>Category:</strong> ${p.category}</p>
            <p><strong>Model:</strong> ${p.model_number}</p>
            <p class="price">$${p.price} 
                <span style="color:#6b7280;text-decoration:line-through;font-size:0.9rem;">
                    $${p.original_price}
                </span>
            </p>
            <p><span class="discount">${p.discount_percent}% off</span></p>
            <p><strong>Condition:</strong> ${p.condition}</p>
            <p><strong>Warranty:</strong> ${p.warranty_period}</p>
            <p class="${availabilityClass}">${availabilityText}</p>

            <div class="action-buttons">
                <button class="edit-btn" data-id="${p.product_id}">
                    <i class="fa fa-pen"></i> Edit
                </button>
                <button class="delete-btn" data-id="${p.product_id}">
                    <i class="fa fa-trash"></i> Delete
                </button>
            </div>
        `;

        productList.appendChild(card);
    });

    attachEventHandlers();
}

// -------------------- EVENT HANDLERS --------------------
function attachEventHandlers() {
    // DELETE HANDLER
    const deleteButtons = document.querySelectorAll(".delete-btn");
    deleteButtons.forEach((btn) => {
        btn.addEventListener("click", async (e) => {
            const productId = e.currentTarget.getAttribute("data-id");
            // const confirmDelete = confirm("Are you sure you want to delete this product?");
            // if (!confirmDelete) return;

            try {
                await ApiService.delete(`/products/${productId}`);
                alert("Product deleted successfully!");
                loadProducts();
            } catch (error) {
                console.error("Error deleting product:", error);
                alert("Failed to delete product. Please try again.");
            }
        });
    });

    // EDIT HANDLER (open empty modal)
    const editButtons = document.querySelectorAll(".edit-btn");
    editButtons.forEach((btn) => {
        btn.addEventListener("click", (e) => {
            currentMode = "update";
            editingProductId = e.currentTarget.getAttribute("data-id");
            openModal();
        });
    });
}

// -------------------- MODAL LOGIC --------------------
addBtn.addEventListener("click", () => {
    currentMode = "create";
    editingProductId = null;
    openModal();
});

closeBtn.addEventListener("click", closeModal);

window.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
});

function openModal() {
    modal.style.display = "flex";
    productForm.reset();
    const submitBtn = productForm.querySelector(".submit-btn");
    submitBtn.textContent = currentMode === "update" ? "Update Product" : "Add Product";
}

function closeModal() {
    modal.style.display = "none";
    productForm.reset();
}

// -------------------- FORM SUBMIT (CREATE / UPDATE) --------------------
productForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const productData = {
        product_id: editingProductId || "P-" + Math.floor(Math.random() * 100000),
        name: document.getElementById("name").value.trim(),
        category: document.getElementById("category").value.trim(),
        brand: document.getElementById("brand").value.trim(),
        model_number: document.getElementById("model_number").value.trim(),
        condition: document.getElementById("condition").value.trim(),
        price: document.getElementById("price").value.trim(),
        original_price: document.getElementById("original_price").value.trim(),
        discount_percent: document.getElementById("discount_percent").value.trim(),
        warranty_period: document.getElementById("warranty_period").value.trim(),
        is_available: document.getElementById("is_available").value,
    };

    // Validate all fields
    for (const [key, value] of Object.entries(productData)) {
        if (!value) {
            alert(`Please fill in the ${key.replace("_", " ")} field.`);
            return;
        }
    }

    try {
        if (currentMode === "create") {
            await ApiService.post("/products/", productData);
            alert("Product added successfully!");
        } else {
            await ApiService.put(`/products/${editingProductId}`, productData);
            alert("Product updated successfully!");
        }

        closeModal();
        loadProducts();
    } catch (error) {
        console.error("Error saving product:", error);
        alert("Failed to save product. Please try again.");
    }
});

// -------------------- FILTER --------------------
function applyFilter(allProducts) {
    const filterValue = filterSelect.value;
    if (filterValue === "all") return allProducts;
    return allProducts.filter((p) => p.is_available === filterValue);
}

document.addEventListener("DOMContentLoaded", loadProducts);
