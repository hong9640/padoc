CREATE TABLE `users` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `username` varchar(255) UNIQUE NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  `email` varchar(255),
  `phone_number` varchar(20),
  `address` text,
  `gender` ENUM ('male', 'female', 'other'),
  `age` integer,
  `created_at` timestamp DEFAULT (now()),
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `doctors` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `doctor_login_id` varchar(255) UNIQUE NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(255) NOT NULL,
  `valid_license_id` varchar(255) UNIQUE NOT NULL,
  `is_verified` boolean NOT NULL DEFAULT false,
  `email` varchar(255) UNIQUE,
  `phone_number` varchar(20),
  `address` text,
  `gender` ENUM ('male', 'female', 'other'),
  `age` integer,
  `created_at` timestamp DEFAULT (now()),
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `user_doctor_access` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `doctor_id` integer NOT NULL,
  `patient_id` integer NOT NULL,
  `status` ENUM ('pending', 'approved', 'rejected', 'terminated') NOT NULL DEFAULT 'pending',
  `created_at` timestamp DEFAULT (now()),
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `voice_informations` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `patient_id` integer NOT NULL,
  `file_path` varchar(255) NOT NULL,
  `status` ENUM ('None', 'voice_a', 'voice_sentence') NOT NULL DEFAULT 'None',
  `jitter_local` float,
  `jitter_rap` float,
  `jitter_ppq5` float,
  `jitter_ddp` float,
  `shimmer_local` float,
  `shimmer_apq3` float,
  `shimmer_apq5` float,
  `shimmer_apq11` float,
  `shimmer_dda` float,
  `hnr` float,
  `nhr` float,
  `f0` float,
  `max_f0` float,
  `min_f0` float,
  `cpp` float,
  `csid` float,
  `created_at` timestamp DEFAULT (now())
);

CREATE TABLE `doctor_notes` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `doctor_id` integer NOT NULL,
  `patient_id` integer NOT NULL,
  `note_content` text NOT NULL,
  `created_at` timestamp DEFAULT (now()),
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `calendar_events` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `patient_id` integer NOT NULL,
  `event_date` date NOT NULL,
  `created_at` timestamp DEFAULT (now()),
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `doctor_user_view_settings` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `doctor_id` integer UNIQUE NOT NULL,
  `connected_patient_order` json,
  `pending_patient_order` json,
  `unconnected_patient_order` json,
  `updated_at` timestamp DEFAULT (now())
);

CREATE TABLE `advanced_training_result` (
  `id` integer PRIMARY KEY AUTO_INCREMENT,
  `petient_id` integer UNIQUE NOT NULL,
  `avg_score` integer,
  `progress` ENUM ('level1', 'level2', 'level3', 'level4'),
  `created_at` timestamp DEFAULT (now())
);

CREATE UNIQUE INDEX `user_doctor_access_index_0` ON `user_doctor_access` (`patient_id`, `doctor_id`);

ALTER TABLE `user_doctor_access` ADD FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`);

ALTER TABLE `user_doctor_access` ADD FOREIGN KEY (`patient_id`) REFERENCES `users` (`id`);

ALTER TABLE `voice_informations` ADD FOREIGN KEY (`patient_id`) REFERENCES `users` (`id`);

ALTER TABLE `doctor_notes` ADD FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`);

ALTER TABLE `doctor_notes` ADD FOREIGN KEY (`patient_id`) REFERENCES `users` (`id`);

ALTER TABLE `calendar_events` ADD FOREIGN KEY (`patient_id`) REFERENCES `users` (`id`);

ALTER TABLE `doctor_user_view_settings` ADD FOREIGN KEY (`doctor_id`) REFERENCES `doctors` (`id`);

ALTER TABLE `advanced_training_result` ADD FOREIGN KEY (`petient_id`) REFERENCES `users` (`id`);
