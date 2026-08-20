/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19-11.7.2-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: chinatour
-- ------------------------------------------------------
-- Server version	11.4.7-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `admin_sessions`
--

DROP TABLE IF EXISTS `admin_sessions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin_sessions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `token` varchar(128) NOT NULL,
  `user_id` int(11) NOT NULL,
  `expires_at` timestamp NOT NULL,
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `token` (`token`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `admin_sessions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `admin_users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin_sessions`
--

LOCK TABLES `admin_sessions` WRITE;
/*!40000 ALTER TABLE `admin_sessions` DISABLE KEYS */;
INSERT INTO `admin_sessions` VALUES
(8,'APwhADlr-qZtXC0AtzhzZoVs9InVEb9IVL2M7mwfog1qa-CgC-9p_LudsZ0LlBdQNo_4Hsgj5_BOts7lGf6gLA',1,'2026-08-20 01:29:14','2026-08-19 01:29:14'),
(9,'ezU30u4UEK0x8jeWyzffDzS1el6ucpXfe5F6zUEUBK3bA-1AX89Cvy4A-ye3z_6rzkweYweoIj4tgogAAXSYKA',1,'2026-08-20 19:54:33','2026-08-19 19:54:33');
/*!40000 ALTER TABLE `admin_sessions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `admin_users`
--

DROP TABLE IF EXISTS `admin_users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin_users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin_users`
--

LOCK TABLES `admin_users` WRITE;
/*!40000 ALTER TABLE `admin_users` DISABLE KEYS */;
INSERT INTO `admin_users` VALUES
(1,'wendy','$2b$12$4npD5zqgzQZIppwWflV0aerM3o/5FzGwvp5cO5admWndyZkDYVt7.','2026-08-18 07:12:11');
/*!40000 ALTER TABLE `admin_users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `contact_messages`
--

DROP TABLE IF EXISTS `contact_messages`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `contact_messages` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(200) NOT NULL,
  `phone` varchar(50) DEFAULT NULL,
  `destination` varchar(50) NOT NULL,
  `travel_date` date DEFAULT NULL,
  `group_size` int(11) DEFAULT NULL,
  `message` text NOT NULL,
  `created_at` timestamp NULL DEFAULT current_timestamp(),
  `read` tinyint(1) DEFAULT 0,
  `priority` varchar(20) NOT NULL DEFAULT 'consultation',
  `ignored` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `contact_messages`
--

LOCK TABLES `contact_messages` WRITE;
/*!40000 ALTER TABLE `contact_messages` DISABLE KEYS */;
INSERT INTO `contact_messages` VALUES
(1,'王大亮','wang.daliang@trs.com.cn','+8618612952584','Beijing','2026-08-21',2,'234123124331','2026-08-18 01:06:03',0,'key',0),
(2,'NingYao','yao.ning@pectera.com','+8613112341234','Beijing','2026-08-12',3,'asdfasdf','2026-08-19 01:05:29',0,'consultation',0);
/*!40000 ALTER TABLE `contact_messages` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `destinations`
--

DROP TABLE IF EXISTS `destinations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `destinations` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `icon` varchar(20) DEFAULT NULL,
  `description` text NOT NULL,
  `order_index` int(11) DEFAULT 0,
  `active` tinyint(1) DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `destinations`
--

LOCK TABLES `destinations` WRITE;
/*!40000 ALTER TABLE `destinations` DISABLE KEYS */;
INSERT INTO `destinations` VALUES
(1,'Beijing','&#x1F3F0;','Explore the Great Wall, Forbidden City, and centuries of imperial history.',0,1),
(2,'Shanghai','&#x1F3DB;&#xFE0F;','The Pearl of the Orient - skyline, art deco, and modern China.',1,1),
(3,'Hong Kong','&#x1F409;','A dazzling mix of East and West - street food, skyscrapers, and culture.',2,1);
/*!40000 ALTER TABLE `destinations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `features`
--

DROP TABLE IF EXISTS `features`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `features` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `icon` varchar(20) DEFAULT NULL,
  `title` varchar(100) NOT NULL,
  `description` text NOT NULL,
  `order_index` int(11) DEFAULT 0,
  `active` tinyint(1) DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `features`
--

LOCK TABLES `features` WRITE;
/*!40000 ALTER TABLE `features` DISABLE KEYS */;
INSERT INTO `features` VALUES
(1,'&#x1F4AC;','English-Speaking Guide','Fluent English communication for a comfortable experience.',0,1),
(2,'&#x1F4C5;','Customized Itineraries','Trips tailored to your interests, pace, and schedule.',1,1),
(3,'&#x1F9F3;','Local Expertise','Born and raised in China- I know hidden gems most tourists miss.',2,1),
(4,'&#x1F4B6;','Best Value','Fair prices with no hidden costs or forced shopping.',3,1),
(5,'&#x1F3AD;&#xFE0F;','No shopping stops','No shopping stops',0,1),
(6,'&#x1F3E8;','Pickup from hotel','Pickup from hotel',0,0),
(7,'&#x1F35C;','Local food recommendations','Local food recommendations',0,1),
(8,'&#x1F38E;','Private & flexible','Private & flexible',0,0);
/*!40000 ALTER TABLE `features` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `itineraries`
--

DROP TABLE IF EXISTS `itineraries`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `itineraries` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `tag` varchar(50) DEFAULT NULL,
  `days` int(11) DEFAULT NULL,
  `price_text` varchar(100) DEFAULT NULL,
  `includes` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`includes`)),
  `excludes` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`excludes`)),
  `published` tinyint(1) DEFAULT 0,
  `order_index` int(11) DEFAULT 0,
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `itineraries`
--

LOCK TABLES `itineraries` WRITE;
/*!40000 ALTER TABLE `itineraries` DISABLE KEYS */;
INSERT INTO `itineraries` VALUES
(1,'Beijing Essentials - 3 Days','Most Popular',3,'From $450/person','[\"Hotel pickup & drop-off\", \"All entrance fees\", \"English-speaking guide\", \"Airport transfer\"]','[\"Flights\", \"Meals (except specified)\", \"Personal expenses\"]',1,0,'2026-08-18 07:15:46'),
(2,'Imperial Beijing - 5 Days','In-Depth',5,'From $750/person','[\"All accommodations in 4-star hotels\", \"All meals as specified\", \"English-speaking guide\", \"All transport & entrance fees\"]','[\"International flights\", \"Visa fees\", \"Travel insurance\", \"Optional activities\"]',1,1,'2026-08-18 07:15:46'),
(3,'Shanghai + Beijing - 7 Days','Two Cities Combo',7,'From $1,100/person','[\"Both cities guides\", \"Domestic flight Beijing-Shanghai\", \"Hotels (4-star standard)\", \"Most meals & entrance fees\"]','[\"International flights\", \"Visa fees\", \"Travel insurance\", \"Free time activities\"]',1,2,'2026-08-20 03:24:14');
/*!40000 ALTER TABLE `itineraries` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `itinerary_days`
--

DROP TABLE IF EXISTS `itinerary_days`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `itinerary_days` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `itinerary_id` int(11) NOT NULL,
  `day_label` varchar(20) NOT NULL,
  `title` varchar(150) NOT NULL,
  `items` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`items`)),
  `order_index` int(11) DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `itinerary_id` (`itinerary_id`),
  CONSTRAINT `itinerary_days_ibfk_1` FOREIGN KEY (`itinerary_id`) REFERENCES `itineraries` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `itinerary_days`
--

LOCK TABLES `itinerary_days` WRITE;
/*!40000 ALTER TABLE `itinerary_days` DISABLE KEYS */;
INSERT INTO `itinerary_days` VALUES
(4,2,'Day 1','Arrival & Old City','[\"Airport pickup\", \"Check-in hotel\", \"Deshengmen wall walk\", \"Zhajiangm noodles dinner\"]',0),
(5,2,'Day 2','Great Wall Deep Dive','[\"Jinshanling Great Wall hike\", \"Local farmhouse lunch\", \"Ming Tombs visit\", \"Kung fu show at Liyuan Theatre\"]',1),
(6,2,'Day 3','Palaces & Temples','[\"Forbidden City (private tour)\", \"Lama Temple\", \"Yonghegong local dinner\", \"Night photography on the city wall\"]',2),
(7,2,'Day 4','Summer Palace & Art','[\"Summer Palace full morning\", \"798 Art District afternoon\", \"Sanlitun nightlife\", \"Hot pot farewell dinner\"]',3),
(8,2,'Day 5','Departure','[\"Free morning - shopping or extra sightseeing\", \"Airport transfer\"]',4),
(9,3,'Days 1-3','Beijing Highlights','[\"Great Wall\", \"Forbidden City\", \"Temple of Heaven\", \"Hutong exploration\", \"Peking duck\"]',0),
(10,3,'Day 4','Fly to Shanghai','[\"Morning flight PEK->SHA\", \"Check in Pudong hotel\", \"The Bund evening walk\", \"Yangshuo noodles nearby\"]',1),
(11,3,'Days 5-6','Shanghai Discovery','[\"Yu Garden & Old Town\", \"French Concession stroll\", \"Shanghai Museum\", \"Lujiazui sky deck\", \"Jing\'an Temple area\"]',2),
(12,3,'Day 7','Departure','[\"Last-minute shopping at Xintiandi\", \"Pudong airport transfer\"]',3),
(13,1,'Day 1','City Center','[\"Tiananmen Square & Forbidden City\", \"Jingshan Park sunset view\", \"Peking Duck dinner\", \"Qianmen Street walk\"]',0),
(14,1,'Day 2','Great Wall + Temple of Heaven','[\"Mutianyu Great Wall (cable car included)\", \"Temple of Heaven park\", \"Hutong bike ride\", \"Tea house experience\"]',1),
(15,1,'Day 3','Summer Palace + Olympics','[\"Summer Palace boat ride\", \"Water Cube & Bird Nest exterior\", \"798 Art District\", \"Farewell dim sum lunch\"]',2);
/*!40000 ALTER TABLE `itinerary_days` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `itinerary_services`
--

DROP TABLE IF EXISTS `itinerary_services`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `itinerary_services` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(100) NOT NULL,
  `icon` varchar(20) DEFAULT NULL,
  `description` text NOT NULL,
  `image_url` varchar(500) DEFAULT NULL,
  `order_index` int(11) DEFAULT 0,
  `active` tinyint(1) DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `itinerary_services`
--

LOCK TABLES `itinerary_services` WRITE;
/*!40000 ALTER TABLE `itinerary_services` DISABLE KEYS */;
INSERT INTO `itinerary_services` VALUES
(1,'Food Recommendations','&#x1F4B3;','Hand-picked local restaurants, street food markets and hidden gems — we plan every meal around your taste.','https://miaobi-lite.bj.bcebos.com/miaobi/5mao/b%275YyX5Lqs57CL6KGXXzE3MzQxMDYwMzAuNzU1MjAyMw%3D%3D%27/0.png',0,1),
(2,'Hotel Recommendations','&#x1F3E8;','From budget-friendly to luxury, we help you book the right hotel in the best location for your itinerary.','https://dimg04.c-ctrip.com/images/300514000000x4kb53F92.jpg',1,1),
(3,'Airport & City Transfers','&#x1F697;','Comfortable private car pick-up and drop-off — airport, train station, and between cities.','/uploads/50af68cd-00b2-4ce4-bca5-1353223ec261.png',2,1),
(4,'Ticket Booking','&#x1F3AB;','We handle entrance tickets, high-speed train and domestic flight bookings so you skip the queues.','/uploads/c325b780-6376-421e-a6af-db5f8accee8e.png',3,1),
(5,'Convenience Services','&#x1F4DE;','We provide thoughtful local‑life assistance during your trip, including travel tips, photo‑spot recommendations, shopping guidance and on‑site emergency support to make your journey worry‑free.','/uploads/36beb1fc-a0a7-486a-a9f6-8aae5d19be57.png',6,1),
(6,'Shopping Guidance Service','','Reliable local specialty store recommendations, shopping‑avoid‑pit tips and souvenir buying advice, help you choose cost‑effective local gifts.','/uploads/3bfbc2ec-3969-401e-9c7c-a62551bb39cc.png',5,1);
/*!40000 ALTER TABLE `itinerary_services` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `reviews`
--

DROP TABLE IF EXISTS `reviews`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `reviews` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `platform` varchar(20) DEFAULT NULL,
  `username` varchar(100) DEFAULT NULL,
  `rating` int(11) DEFAULT 5,
  `text` text NOT NULL,
  `source_name` varchar(100) DEFAULT NULL,
  `source_url` varchar(500) DEFAULT NULL,
  `show_rating` tinyint(1) DEFAULT 1,
  `order_index` int(11) DEFAULT 0,
  `active` tinyint(1) DEFAULT 1,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `reviews`
--

LOCK TABLES `reviews` WRITE;
/*!40000 ALTER TABLE `reviews` DISABLE KEYS */;
INSERT INTO `reviews` VALUES
(1,'x','@sarah_travels',5,'We had an amazing day exploring Beijing with Wendy. The Great Wall was incredible — she knew all the best spots and avoided the tourist traps. Highly recommend!','Sarah Mitchell','https://x.com/sarah_travels/status/example',1,0,1),
(2,'instagram','',5,'Professional, friendly, and incredibly knowledgeable. The Forbidden City tour was the highlight of our trip. Wendy made history come alive!','James Turner','',1,1,1),
(3,'facebook','',5,'We did the 3-day Beijing tour — absolutely fantastic experience from start to finish. The hutong walk and Peking duck dinner were unforgettable.','Lukas Klein','',1,2,1);
/*!40000 ALTER TABLE `reviews` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `site_settings`
--

DROP TABLE IF EXISTS `site_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `site_settings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `site_name` varchar(100) NOT NULL DEFAULT 'Wendy''s China Tour',
  `site_tagline` text DEFAULT NULL,
  `footer_text` text DEFAULT NULL,
  `contact_wechat` varchar(100) DEFAULT NULL,
  `contact_whatsapp` varchar(50) DEFAULT NULL,
  `contact_email` varchar(200) DEFAULT NULL,
  `response_time` text DEFAULT NULL,
  `about_photo_url` varchar(500) DEFAULT NULL,
  `about_bio` text DEFAULT NULL,
  `about_philosophy` text DEFAULT NULL,
  `about_languages` varchar(500) DEFAULT NULL,
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `site_settings`
--

LOCK TABLES `site_settings` WRITE;
/*!40000 ALTER TABLE `site_settings` DISABLE KEYS */;
INSERT INTO `site_settings` VALUES
(1,'Wendy\'s China Tour','Discover China with a Local Guide\nPrivate, personalized journeys designed around your interests — from ancient landmarks and vibrant cities to hidden villages, local food, and authentic everyday life.','Personalized tours in Beijing, Shanghai & Hong Kong','wechat-123','+8613112341234','1112223@qq.com','2-4hours','/uploads/5a650702-b007-4a08-bb83-d9786e83a998.jpg','My Name is Wendy，Born and raised in China, I\'ve spent the last decade showing visitors from around the world what makes Beijing or Other cities truly special. I believe travel isn\'t just about seeing sights — it\'s about connecting with people, tasting real food, and understanding the stories behind the walls.','I love showing visitors the real, local side of China\nStreet food markets, hutong alleys & hidden gems most tourists miss\nTravel at your own pace - no rushing, no tourist traps\nEvery trip is designed around what sparks your curiosity','Mandarin — Native\nEnglish — Fluent ','2026-08-20 02:55:05');
/*!40000 ALTER TABLE `site_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `theme_settings`
--

DROP TABLE IF EXISTS `theme_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `theme_settings` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `preset_name` varchar(50) NOT NULL,
  `slug` varchar(50) NOT NULL,
  `primary_color` varchar(7) NOT NULL DEFAULT '#C41E3A',
  `primary_dark_color` varchar(7) NOT NULL DEFAULT '#9B1830',
  `text_color` varchar(7) NOT NULL DEFAULT '#2D2D2D',
  `text_light_color` varchar(7) NOT NULL DEFAULT '#666666',
  `bg_color` varchar(7) NOT NULL DEFAULT '#FFFFFF',
  `bg_alt_color` varchar(7) NOT NULL DEFAULT '#F8F8F8',
  `border_color` varchar(7) NOT NULL DEFAULT '#E5E5E5',
  `hero_gradient_start` varchar(7) NOT NULL DEFAULT '#C41E3A',
  `hero_gradient_end` varchar(7) NOT NULL DEFAULT '#9B1830',
  `is_active` tinyint(1) DEFAULT 1,
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `theme_settings`
--

LOCK TABLES `theme_settings` WRITE;
/*!40000 ALTER TABLE `theme_settings` DISABLE KEYS */;
INSERT INTO `theme_settings` VALUES
(1,'Classic Red','classic-red','#C41E3A','#9B1830','#2D2D2D','#666666','#ffffff','#F8F8F8','#E5E5E5','#C41E3A','#9B1830',0,'2026-08-20 08:43:39'),
(2,'Ocean Blue','ocean-blue','#1E6FC4','#165090','#2D2D2D','#666666','#FFFFFF','#F8F8F8','#E5E5E5','#1E6FC4','#165090',1,'2026-08-20 08:43:39'),
(3,'Jade Green','jade-green','#1B8C5A','#146B45','#2D2D2D','#666666','#FFFFFF','#F8F8F8','#E5E5E5','#1B8C5A','#146B45',0,'2026-08-20 01:51:40'),
(4,'Royal Gold','royal-gold','#B8860B','#8A6608','#2D2D2D','#666666','#FFFFFF','#F8F8F8','#E5E5E5','#B8860B','#8A6608',0,'2026-08-19 10:34:19');
/*!40000 ALTER TABLE `theme_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tour_highlights`
--

DROP TABLE IF EXISTS `tour_highlights`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tour_highlights` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `tour_id` int(11) NOT NULL,
  `title` varchar(150) NOT NULL,
  `description` text NOT NULL,
  `image_url` varchar(500) DEFAULT NULL,
  `order_index` int(11) DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `tour_id` (`tour_id`),
  CONSTRAINT `tour_highlights_ibfk_1` FOREIGN KEY (`tour_id`) REFERENCES `tours` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=160 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tour_highlights`
--

LOCK TABLES `tour_highlights` WRITE;
/*!40000 ALTER TABLE `tour_highlights` DISABLE KEYS */;
INSERT INTO `tour_highlights` VALUES
(136,2,'The Bund','Iconic colonial waterfront with views of Pudong\'s super-skyline.','https://img1.baidu.com/it/u=837789353,3550904663&fm=253&app=120&f=JPEG?w=800&h=982',0),
(137,2,'French Concession','Tree-lined streets, historic villas, and great brunch spots.','https://photo.tuchong.com/15508564/f/805969061.jpg',1),
(138,2,'Yu Garden','A classical Chinese garden in the heart of old town.','/uploads/8233620b-765c-4ce2-82aa-3ddbdff367e7.webp',2),
(139,2,'Jing\'an Temple','Gold-covered temple rising from a modern shopping district.','https://miaobi-lite.cdn.bcebos.com/miaobi/5mao/b%27NzIw6ZWc5aS0XzE3MzAxODI2MDQuMjczMTAyMw%3D%3D%27/0.png',3),
(140,2,'Shanghai Tower','China\'s tallest building - 632m up to the observation deck.','https://pic.rmb.bdstatic.com/bjh/250227/dump/7f15cc3418e32710a313c9fa1c05e2f6.jpeg?x-bce-process=image/watermark,bucket_baidu-rmb-video-cover-1,image_YmpoL25ld3MvNjUzZjZkMjRlMDJiNjdjZWU1NzEzODg0MDNhYTQ0YzQucG5n,type_RlpMYW5UaW5nSGVpU01HQg==,w_21,text_QOiwgeivtOmmmeawtOacieavkg==,size_21,x_16,y_16,interval_2,color_FFFFFF,effect_softoutline,shc_000000,blr_2,align_1',4),
(141,2,'Street Food','Candied hawthorn, scallion pancakes, and more.','https://gips3.baidu.com/it/u=511042153,3583356609&fm=3074&app=3074&f=JPEG',5),
(142,1,'Great Wall of China','Hike the restored sections at Mutianyu or the wilder Jinshanling.','https://pic.rmb.bdstatic.com/bjh/3910ba5392bec0816165baee3cd03f277247.jpeg@h_1280',0),
(143,1,'Forbidden City','Explore the world\'s largest palace complex - 999.5 rooms across 72 hectares.','https://img2.baidu.com/it/u=2171983718,3190423094&fm=253&app=120&f=JPEG?w=800&h=1067',1),
(144,1,'Temple of Heaven','Where emperors prayed for good harvests - now a park loved by locals.','https://img0.baidu.com/it/u=4130227170,2225162551&fm=253&fmt=auto&app=120&f=JPEG?w=1206&h=800',2),
(145,1,'Summer Palace','A stunning lakeside retreat with gardens, pavilions, and long corridors.','https://img0.baidu.com/it/u=3306580018,2521320886&fm=253&app=138&f=JPEG?w=771&h=500',3),
(146,1,'hutong Walks','Get lost in narrow alleyways and discover real Beijing life.','https://img2.baidu.com/it/u=3331599551,189888452&fm=253&fmt=auto&app=138&f=JPEG?w=357&h=500',4),
(147,1,'Peking Duck','Try the famous roasted duck - we go to the best local spots.','https://b0.bdstatic.com/ugc/lJrHGRPUyidmhdJMXJurQgaf7fcb32d1b7bdc7f549a20ccfb14fa4.jpg',5),
(154,3,'Victoria Peak','Panoramic views of the harbor - best at sunset.','https://copyright.bdstatic.com/vcg/creative/0412d201ef5d0644d57130a80427b01f.jpg@wm_1,k_cGljX2JqaHdhdGVyLmpwZw==',0),
(155,3,'Victoria Harbour','Victoria Harbour is a famous natural deep-water harbour located between Hong Kong Island and the Kowloon Peninsula. It is the economic and cultural heart of the city, known globally for its stunning skyline and breathtaking night views.','https://img0.baidu.com/it/u=1655496485,1391297270&fm=253&fmt=auto&app=120&f=JPEG?w=1324&h=800',1),
(156,3,'Lantau Island','The Big Buddha, Po Lin Monastery, and ocean breezes.','https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQnOrIAui4N5F5tE2zs9FzAkArBHB5WP6UteflBKWylEw&s=10',2),
(157,3,'Dim Sum Brunch','Cart-pushing dim sum houses - a Cantonese tradition.','https://rachelgouk.com/wp-content/uploads/2020/09/yen-cha-dim-sum-shanghai-w.jpg',3),
(158,3,'Lamma Island','A laid-back escape with coastal walks and fresh seafood.','https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR9UH0ZrGtJhA0kFqAOS7otOf_Gas0S5P0sjOH5kulbTEX6nPqwdlYSGIc&s=10',4),
(159,3,'Night Markets','Street food, bargains, and pure sensory overload.','https://www.sassyhongkong.com/wp-content/uploads/2025/01/GettyImages-2157597131-scaled-e1736215698216.jpg',5);
/*!40000 ALTER TABLE `tour_highlights` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tours`
--

DROP TABLE IF EXISTS `tours`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `tours` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `slug` varchar(50) NOT NULL,
  `label` varchar(100) NOT NULL,
  `tagline` text DEFAULT NULL,
  `description` text NOT NULL,
  `image_url` varchar(500) DEFAULT NULL,
  `order_index` int(11) DEFAULT 0,
  `active` tinyint(1) DEFAULT 1,
  `updated_at` timestamp NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `slug` (`slug`)
) ENGINE=InnoDB AUTO_INCREMENT=38 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tours`
--

LOCK TABLES `tours` WRITE;
/*!40000 ALTER TABLE `tours` DISABLE KEYS */;
INSERT INTO `tours` VALUES
(1,'beijing','Beijing','The Heart of Chinese Civilization','Beijing is a city where centuries of history live alongside modern life — ancient palaces, quiet hutongs, bustling neighborhoods, and timeless traditions. I\'ll take you beyond the famous sights to discover the stories, flavors, and hidden corners that make Beijing truly special.','https://pic.rmb.bdstatic.com/bjh/news/2f22fa52e9a93f5c7c28eb5cf050b136.jpeg',0,1,'2026-08-20 02:22:11'),
(2,'shanghai','Shanghai','The Pearl of the Orient','Shanghai is where East meets West - Art Deco mansions stand beside futuristic skyscrapers. I\'ll show you the Bund at sunrise, hidden French Concession cafes, and the incredible skyline that changes every year.','https://img2.baidu.com/it/u=1693411899,4281001659&fm=253&fmt=auto&app=120&f=JPEG?w=1212&h=800',1,1,'2026-08-20 02:23:03'),
(3,'hong-kong','Hong Kong','East Meets West','Hong Kong is compact, electric, and endlessly surprising. From neon-lit street markets to tranquil mountain trails, this former British colony has a pulse all its own. Let me show you the real Hong Kong beyond Victoria Peak.','https://copyright.bdstatic.com/vcg/creative/b9a98d3cfe3f030a2a3e5eb58da2ed3f.jpg@wm_1,k_cGljX2JqaHdhdGVyLmpwZw==',2,1,'2026-08-20 03:37:06');
/*!40000 ALTER TABLE `tours` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'chinatour'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-08-20 18:27:44
