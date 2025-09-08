# Dowel Pin Management System

A comprehensive web-based management system for dowel pin manufacturing businesses. Built with Flask and modern web technologies.

## Features

### 🏠 Dashboard
- **Real-time Statistics**: View total clients, workers, orders, products, and inventory
- **Recent Activities**: Monitor latest orders and worker activities
- **Quick Actions**: Add new clients, workers, products, and orders directly from dashboard
- **Revenue Tracking**: Monitor total revenue from completed orders
- **Stock Alerts**: Identify low stock products

### 👥 Client Management
- **Add New Clients**: Complete client information including GST, credit limits
- **Client Database**: Store and manage client contact details
- **Delete Clients**: Remove clients (with order dependency checks)
- **Search & Filter**: Easy client lookup and management

### 👷 Worker Management
- **Worker Profiles**: Complete worker information with departments
- **Hourly Rate Tracking**: Monitor worker compensation
- **Department Assignment**: Organize workers by production areas
- **Join Date Tracking**: Monitor worker tenure

### 📦 Product Management
- **Product Catalog**: Manage dowel pin specifications
- **Stock Tracking**: Monitor current and minimum stock levels
- **Supplier Information**: Track material suppliers
- **Price Management**: Set and update pricing per kilogram

### 🛒 Order Management
- **Order Creation**: Create new orders with client and product selection
- **Priority Levels**: Set order urgency (Low, Normal, High, Urgent)
- **Status Tracking**: Monitor order progress (Pending, In Progress, Completed)
- **Due Date Management**: Track delivery deadlines
- **Automatic Calculations**: Weight and total amount calculations

### 📊 Inventory Management
- **Stock Updates**: Record received and used materials
- **Balance Tracking**: Real-time stock level monitoring
- **Supplier Tracking**: Monitor material sources
- **Cost Analysis**: Track material costs per kilogram

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome 6
- **Styling**: Custom CSS with modern gradients and animations

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DowelPinManagementSystem
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   Open your browser and navigate to `http://localhost:5000`

## Desktop App (Electron)

### Prerequisites
- Node.js 18+
- Python 3.10+

### Install desktop dependencies
```bash
npm install
```

### Run the desktop app (development)
```bash
npm run start
```
This starts Flask on `127.0.0.1:5010` and opens the Electron window.

### Build installers
```bash
npm run dist
```
Installers will be generated per-platform (Windows: NSIS, macOS: DMG, Linux: AppImage).

Notes:
- Electron starts Flask with env vars `ELECTRON=1` and `FLASK_PORT=5010`.
- Ensure your system `python` (or `python3`) runs the app; adjust `electron/main.js` if needed.

## Database Structure

The system uses SQLite3 with the following tables:

- **Clients**: Client information and credit limits
- **Workers**: Worker details and department assignments
- **Products**: Product specifications and stock levels
- **Orders**: Order details with client and product relationships
- **Inventory**: Stock movement and balance tracking

## API Endpoints

### Client Management
- `POST /api/add_client` - Add new client
- `DELETE /api/delete_client/<id>` - Delete client

### Worker Management
- `POST /api/add_worker` - Add new worker
- `DELETE /api/delete_worker/<id>` - Delete worker

### Product Management
- `POST /api/add_product` - Add new product
- `DELETE /api/delete_product/<id>` - Delete product

### Order Management
- `POST /api/add_order` - Create new order
- `DELETE /api/delete_order/<id>` - Delete order

### Inventory Management
- `POST /api/add_inventory` - Add inventory record
- `DELETE /api/delete_inventory/<id>` - Delete inventory record

### Data Retrieval
- `GET /api/get_clients` - Get all clients
- `GET /api/get_products` - Get all products

## Sample Data

The system comes with 5 sample entries for each entity:
- **Clients**: ABC Industries, XYZ Corporation, Delta Manufacturing, etc.
- **Products**: Various dowel pin sizes (3x2, 3x3, 4x2, etc.)
- **Workers**: Production, Quality, and Maintenance staff
- **Orders**: Sample orders with different statuses and priorities
- **Inventory**: Sample stock movements and balances

## Scalability Features

- **Database Design**: Optimized for 50+ records in each category
- **Efficient Queries**: Fast data retrieval with proper indexing
- **Modular Architecture**: Easy to extend with new features
- **Responsive Design**: Works on all device sizes

## Security Features

- **Input Validation**: Server-side validation for all forms
- **SQL Injection Protection**: Parameterized queries
- **Data Integrity**: Foreign key constraints and dependency checks
- **Error Handling**: Comprehensive error handling and user feedback

## User Interface

- **Modern Design**: Clean, professional interface with gradient backgrounds
- **Responsive Layout**: Mobile-friendly design
- **Interactive Elements**: Hover effects, animations, and smooth transitions
- **Color-coded Status**: Visual indicators for different states
- **Intuitive Navigation**: Easy-to-use navigation between modules

## Usage Examples

### Adding a New Client
1. Navigate to Clients page
2. Click "Add New Client" button
3. Fill in client details (name, phone, email, address, GST, credit limit)
4. Click "Add Client" to save

### Creating a New Order
1. Go to Orders page or use Quick Actions on dashboard
2. Click "Create New Order"
3. Select client and product from dropdowns
4. Enter quantity and due date
5. Set priority level
6. Click "Create Order" to save

### Managing Inventory
1. Navigate to Inventory page
2. Click "Add Inventory Record"
3. Select product and enter date
4. Input received and used quantities
5. Add supplier and cost information
6. Save the record

## Browser Compatibility

- Chrome (recommended)
- Firefox
- Safari
- Edge

## System Requirements

- **Python**: 3.7 or higher
- **Memory**: 512MB RAM minimum
- **Storage**: 100MB free space
- **Browser**: Modern web browser with JavaScript enabled

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   - Change port in `app.py` or stop other services using port 5000

2. **Database Errors**
   - Delete `dowel_pin_system.db` file and restart application
   - Check file permissions in the project directory

3. **Import Errors**
   - Ensure all requirements are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

### Error Logs

Check the console output for detailed error messages and stack traces.

## Future Enhancements

- **User Authentication**: Login system with role-based access
- **Advanced Reporting**: Charts, graphs, and export functionality
- **Email Notifications**: Automated alerts for low stock and due dates
- **Mobile App**: Native mobile application
- **API Integration**: Connect with external systems
- **Multi-language Support**: Internationalization features

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the code comments and documentation

## Version History

- **v1.0.0** - Initial release with core functionality
- Complete CRUD operations for all entities
- Modern web interface
- Sample data included
- Responsive design

---

**Built with ❤️ for efficient dowel pin manufacturing management**



