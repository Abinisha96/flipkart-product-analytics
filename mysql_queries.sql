use flipkart_analytics;

CREATE TABLE `seller_performance` (
  `product_id` int NOT NULL,
  `category` varchar(100) NOT NULL,
  `sub_category` varchar(100) NOT NULL,
  `product_name` varchar(255) NOT NULL,
  `brand` varchar(100) NOT NULL,
  `seller_name` varchar(150) NOT NULL,
  `rating` decimal(3,1) NOT NULL,
  `rating_category` varchar(50) NOT NULL,
  `num_reviews` int NOT NULL,
  `stock_status` varchar(50) NOT NULL,
  PRIMARY KEY (`product_id`)
);

CREATE TABLE `flipkart_other_products` (
  `product_id` int NOT NULL,
  `product_name` varchar(255) NOT NULL,
  `category` varchar(100) DEFAULT NULL,
  `sub_category` varchar(100) DEFAULT NULL,
  `brand` varchar(100) DEFAULT NULL,
  `retail_price` decimal(10,2) DEFAULT NULL,
  `discount_price` decimal(10,2) DEFAULT NULL,
  `discount_percentage` decimal(5,2) DEFAULT NULL,
  `discount_amount` decimal(10,2) DEFAULT NULL,
  `price_difference` decimal(10,2) DEFAULT NULL,
  `rating` decimal(3,2) DEFAULT NULL,
  `num_reviews` int DEFAULT NULL,
  `seller_name` varchar(150) DEFAULT NULL,
  `stock_status` varchar(50) DEFAULT NULL,
  `rating_category` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`product_id`)
);

CREATE TABLE `category_catalog` (
  `product_id` int NOT NULL,
  `category` varchar(100) NOT NULL,
  `sub_category` varchar(100) NOT NULL,
  `product_name` varchar(255) NOT NULL,
  `brand` varchar(100) NOT NULL,
  `retail_price` decimal(10,2) NOT NULL,
  `discount_price` decimal(10,2) NOT NULL,
  `discount_percentage` decimal(5,2) NOT NULL,
  `discount_amount` decimal(10,2) NOT NULL,
  `rating` decimal(3,1) NOT NULL,
  `rating_category` varchar(50) NOT NULL,
  `num_reviews` int NOT NULL,
  `product_url` varchar(500) NOT NULL,
  PRIMARY KEY (`product_id`)
);
CREATE OR REPLACE VIEW all_products AS
SELECT 
    product_id, product_name, category, sub_category, brand,
    retail_price, discount_price, discount_percentage, discount_amount,
    rating, rating_category, num_reviews, seller_name, stock_status,
    'Other products' AS source_table
FROM flipkart_other_products
UNION ALL
SELECT 
    product_id, product_name, category, sub_category, brand,
    retail_price, discount_price, discount_percentage, discount_amount,
    rating, rating_category, num_reviews, NULL AS seller_name, NULL AS stock_status,
    'Category catalog' AS source_table
FROM category_catalog
UNION ALL
SELECT 
    product_id, product_name, category, sub_category, brand,
    NULL AS retail_price, NULL AS discount_price, NULL AS discount_percentage, NULL AS discount_amount,
    rating, rating_category, num_reviews, seller_name, stock_status,
    'Seller performance' AS source_table
FROM seller_performance;


-- 1. Total listings and average rating
SELECT COUNT(*) AS product_listings, ROUND(AVG(rating), 2) AS avg_rating
FROM all_products;

-- 2. Min, max and average retail price
SELECT MIN(retail_price) AS min_price, MAX(retail_price) AS max_price,
       ROUND(AVG(retail_price), 2) AS avg_price
FROM all_products;

-- 3. Min, max and average discount %
SELECT MIN(discount_percentage) AS min_pct, MAX(discount_percentage) AS max_pct,
       ROUND(AVG(discount_percentage), 2) AS avg_pct
FROM all_products;

-- 4. Products with discount above 30%
SELECT product_id, product_name, discount_percentage
FROM all_products
WHERE discount_percentage > 30
ORDER BY discount_percentage DESC;

-- 5. Products rated 4.0 or higher
SELECT product_id, product_name, rating
FROM all_products
WHERE rating >= 4.0
ORDER BY rating DESC;

-- 6. Listings per category and sub-category
SELECT category, sub_category, COUNT(*) AS listings
FROM all_products
GROUP BY category, sub_category
ORDER BY category, listings DESC;

-- 7. Average discount % per category
SELECT category, ROUND(AVG(discount_percentage), 2) AS avg_discount_pct
FROM all_products
GROUP BY category
ORDER BY avg_discount_pct DESC;

-- 8. Categories with more than 100 listings
SELECT category, COUNT(*) AS listings
FROM all_products
GROUP BY category
HAVING COUNT(*) > 100;

-- 9. Brands with more than 10 listings
SELECT brand, COUNT(*) AS listings
FROM all_products
GROUP BY brand
HAVING COUNT(*) > 10
ORDER BY listings DESC;

-- 10. Top 10 products by discount %
SELECT product_id, product_name, discount_percentage
FROM all_products
ORDER BY discount_percentage DESC
LIMIT 10;

-- 11. Sellers by average rating and total reviews
SELECT seller_name, ROUND(AVG(rating), 2) AS avg_rating, SUM(num_reviews) AS total_reviews
FROM all_products
WHERE seller_name IS NOT NULL
GROUP BY seller_name
ORDER BY avg_rating DESC;

-- 12. Sellers with more than 10,000 total reviews
SELECT seller_name, SUM(num_reviews) AS total_reviews
FROM all_products
WHERE seller_name IS NOT NULL
GROUP BY seller_name
HAVING SUM(num_reviews) > 10000
ORDER BY total_reviews DESC;

-- 13. Discount price above average (subquery)
SELECT product_id, product_name, discount_price
FROM all_products
WHERE discount_price > (SELECT AVG(discount_price) FROM all_products);

-- 14. Combine the three tables (UNION ALL)
SELECT product_id, product_name, rating, num_reviews, seller_name FROM flipkart_other_products
UNION ALL
SELECT product_id, product_name, rating, num_reviews, NULL FROM category_catalog
UNION ALL
SELECT product_id, product_name, rating, num_reviews, seller_name FROM seller_performance;

-- 15. Listings joined to seller summary (JOIN + view)
CREATE OR REPLACE VIEW seller_summary AS
SELECT
    seller_name,
    COUNT(*) AS total_products,
    ROUND(AVG(rating), 2) AS avg_rating,
    SUM(num_reviews) AS total_reviews
FROM all_products
WHERE seller_name IS NOT NULL
GROUP BY seller_name;

SELECT p.product_name, p.rating, p.num_reviews, p.stock_status,
s.avg_rating AS seller_avg_rating, s.total_reviews AS seller_total_reviews
FROM all_products p
JOIN seller_summary s ON p.seller_name = s.seller_name;




