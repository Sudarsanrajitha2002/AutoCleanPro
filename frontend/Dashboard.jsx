import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Dashboard.css';

function Dashboard() {
  const [employees, setEmployees] = useState([]);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [empRes, taskRes] = await Promise.all([
        axios.get('http://localhost:5000/api/employees'),
        axios.get('http://localhost:5000/api/tasks')
      ]);
      setEmployees(empRes.data);
      setTasks(taskRes.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching data:', error);
      setLoading(false);
    }
  };

  const handleMatchTask = async (taskId) => {
    try {
      const response = await axios.post('http://localhost:5000/api/match', {
        task_id: taskId
      });
      alert(`Matched with: ${response.data.matched_employee}`);
    } catch (error) {
      console.error('Error matching task:', error);
    }
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="dashboard">
      <h1>AutoCleanPro Dashboard</h1>
      
      <div className="section">
        <h2>Available Employees</h2>
        <div className="grid">
          {employees.map(emp => (
            <div key={emp.id} className="card">
              <h3>{emp.name}</h3>
              <p>Experience: {emp.experience} years</p>
              <p>Rating: {emp.rating}/5.0</p>
            </div>
          ))}
        </div>
      </div>

      <div className="section">
        <h2>Pending Tasks</h2>
        <div className="grid">
          {tasks.map(task => (
            <div key={task.id} className="card">
              <h3>{task.type}</h3>
              <p>Location: {task.location}</p>
              <p>Status: {task.status}</p>
              <button onClick={() => handleMatchTask(task.id)}>
                Match Employee
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
