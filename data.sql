-- Sample HR Employee Data
INSERT INTO employees
(name, department, role, salary, performance_score, years_experience, location, joining_date)
VALUES
('Priya Sharma', 'Engineering', 'Senior Software Engineer', 95000, 4.8, 6, 'Bangalore', '2019-03-15'),
('Rahul Verma', 'Engineering', 'Software Engineer', 72000, 4.2, 3, 'Hyderabad', '2021-06-01'),
('Anjali Singh', 'Data Science', 'ML Engineer', 98000, 4.9, 7, 'Bangalore', '2018-11-20'),
('Rohan Mehta', 'Product', 'Product Manager', 105000, 4.5, 8, 'Mumbai', '2017-08-10'),
('Sneha Patel', 'Engineering', 'Tech Lead', 115000, 4.7, 9, 'Bangalore', '2016-04-05'),
('Amit Kumar', 'HR', 'HR Manager', 68000, 3.9, 5, 'Delhi', '2020-01-15'),
('Deepika Nair', 'Data Science', 'Data Analyst', 75000, 4.3, 4, 'Bangalore', '2021-02-28'),
('Vikram Joshi', 'Engineering', 'DevOps Engineer', 88000, 4.6, 6, 'Pune', '2019-07-22'),
('Kavya Reddy', 'Finance', 'Financial Analyst', 78000, 4.1, 5, 'Hyderabad', '2020-09-10'),
('Arjun Nair', 'Engineering', 'Software Engineer', 70000, 3.8, 2, 'Chennai', '2022-03-01'),
('Meera Iyer', 'Product', 'Product Analyst', 82000, 4.4, 5, 'Bangalore', '2020-06-15'),
('Sanjay Gupta', 'Engineering', 'Senior Software Engineer', 92000, 4.5, 7, 'Bangalore', '2018-09-30'),
('Pooja Desai', 'Data Science', 'Senior ML Engineer', 110000, 4.8, 8, 'Mumbai', '2017-12-01'),
('Kiran Rao', 'HR', 'HR Executive', 55000, 3.7, 3, 'Pune', '2022-01-10'),
('Naveen Pillai', 'Finance', 'Finance Manager', 95000, 4.6, 9, 'Delhi', '2016-08-20'),
('Tanya Malhotra', 'Engineering', 'QA Engineer', 65000, 4.0, 4, 'Noida', '2021-05-12'),
('Suresh Babu', 'Data Science', 'Data Engineer', 85000, 4.4, 5, 'Hyderabad', '2020-03-25'),
('Riya Kapoor', 'Product', 'Senior Product Manager', 120000, 4.9, 10, 'Bangalore', '2015-11-15'),
('Manoj Tiwari', 'Engineering', 'Software Architect', 130000, 4.7, 12, 'Bangalore', '2013-06-01'),
('Divya Menon', 'Finance', 'Senior Financial Analyst', 88000, 4.3, 6, 'Chennai', '2019-04-18');

-- Generate embeddings for all employees
UPDATE employees
SET emp_vector = embedding(
  'text-embedding-005',
  name || ' ' || department || ' ' || role || ' ' || location
)::vector;
