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


/*Find the total number of product listings and the average customer rating.*/
select count(*) as product_listings,
ROUND(AVG(rating), 2) as average_customer_rating
from flipkart_other_products;

/*Find the minimum, maximum, and average retail price.*/
select round(min(retail_price),2) as Min_retail_price,
round(max(retail_price),2) as Max_retail_price,
round(avg(retail_price),2) as Avg_retail_price
from flipkart_other_products;

/*Find the minimum, maximum, and average calculated discount percentage.*/
select round(min(discount_percentage),2) as Min_discount_percentage,
round(max(discount_percentage),2) as Max_discount_percentage,
round(avg(discount_percentage),2) as Avg_discount_percentage
from flipkart_other_products;

/*Find products with a calculated discount percentage greater than 30%*/
select * from flipkart_other_products
where discount_percentage > 30
order by product_name;

/*Find products with a customer rating of 4.0 or higher.*/
select * from flipkart_other_products
where rating >= 4.0
order by rating desc;

/*Find the number of product listings in each category and subcategory.*/
select category, sub_category, count(*) as product_listings from flipkart_other_products
group by category, sub_category 
order by category;

/*Find the average calculated discount percentage for each category.*/
select category, round(avg(discount_percentage),2) as Avg_discount_percentage
from flipkart_other_products
group by category
order by Avg_discount_percentage;

/*Find categories having more than 100 product listings.*/
select category, count(*) as product_listings
from flipkart_other_products
group by category
having count(*) > 100
order by category;

/*Find brands having more than 10 product listings.*/
select brand, count(*) as product_listings
from flipkart_other_products
group by brand
having count(*) > 10
order by brand;

/*Find the top 10 products with the highest calculated discount percentage.*/
select * from flipkart_other_products
order by discount_percentage desc
limit 10  ;

/*Find sellers whose listed products have more than 10,000 customer reviews in total.*/
select seller_name, sum(num_reviews) as total_reviews from flipkart_other_products
group by seller_name
having sum(num_reviews) > 10000
order by total_reviews;

/*Compare sellers by average product rating and total customer review count.*/
select seller_name,
count(*) as product_listings, round(avg(rating),2) as avg_product_rating,
sum(num_reviews) as total_reviews
from flipkart_other_products
group by seller_name
order by seller_name, avg_product_rating;

/*Find products whose discount price is higher than the average discount price using a 
subquery.*/

select * from flipkart_other_products where discount_price > 
(select avg(discount_price) from flipkart_other_products);

/*Combine records from multiple product tables using UNION ALL, selecting 
corresponding columns in the same order and using NULL for unavailable fields. */
select product_id,product_name,rating,num_reviews, NULL AS seller_name FROM category_catalog
UNION ALL
select product_id,product_name,rating,num_reviews,seller_name FROM seller_performance;


/*Create a seller-summary view and join it to product listings using seller_name. 
Display the product name, product rating, review count, stock status, seller’s average 
product rating, and seller’s total review count.*/
CREATE VIEW seller_summary AS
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
JOIN seller_summary s ON p.seller_name = s.seller_name




