import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)

# Migrations
migration_order = """<?php
use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('orders', function (Blueprint $table) {
            $table->id();
            $table->string('customer_name');
            $table->string('status')->default('pending');
            $table->decimal('total_amount', 8, 2)->default(0);
            $table->timestamps();
        });

        Schema::create('order_items', function (Blueprint $table) {
            $table->id();
            $table->foreignId('order_id')->constrained('orders')->onDelete('cascade');
            $table->integer('menu_id');
            $table->integer('quantity');
            $table->decimal('price', 8, 2);
            $table->timestamps();
        });

        Schema::create('reservations', function (Blueprint $table) {
            $table->id();
            $table->string('customer_name');
            $table->integer('table_number');
            $table->dateTime('reservation_time');
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('reservations');
        Schema::dropIfExists('order_items');
        Schema::dropIfExists('orders');
    }
};
"""
create_file("order-service/database/migrations/2023_10_12_000000_create_order_tables.php", migration_order)

# Models
create_file("order-service/app/Models/Order.php", """<?php
namespace App\\Models;
use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;

class Order extends Model {
    use HasFactory;
    protected $fillable = ['customer_name', 'status', 'total_amount'];
    public function items() {
        return $this->hasMany(OrderItem::class);
    }
}
""")

create_file("order-service/app/Models/OrderItem.php", """<?php
namespace App\\Models;
use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;

class OrderItem extends Model {
    use HasFactory;
    protected $fillable = ['order_id', 'menu_id', 'quantity', 'price'];
}
""")

create_file("order-service/app/Models/Reservation.php", """<?php
namespace App\\Models;
use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;

class Reservation extends Model {
    use HasFactory;
    protected $fillable = ['customer_name', 'table_number', 'reservation_time'];
}
""")

# Controller
controller = """<?php
namespace App\\Http\\Controllers;

use App\\Models\\Order;
use App\\Models\\OrderItem;
use App\\Models\\Reservation;
use Illuminate\\Http\\Request;
use Illuminate\\Support\\Facades\\Http;

class OrderController extends Controller
{
    public function storeOrder(Request $request)
    {
        $validated = $request->validate([
            'customer_name' => 'required|string',
            'items' => 'required|array',
            'items.*.menu_id' => 'required|integer',
            'items.*.quantity' => 'required|integer',
            'items.*.price' => 'required|numeric',
        ]);

        $order = Order::create([
            'customer_name' => $validated['customer_name'],
            'total_amount' => collect($validated['items'])->sum(fn($i) => $i['quantity'] * $i['price']),
        ]);

        foreach ($validated['items'] as $item) {
            $order->items()->create($item);
        }

        // Dispatch job to rabbitmq queue 'order_stock_queue'
        // Since we don't have the Menu model here, we dispatch a generic job or publish directly.
        // We can just use Laravel's Queue directly.
        dispatch(new \\App\\Jobs\\OrderStockJob(['items' => $validated['items']]))->onQueue('order_stock_queue');

        // Also notify notification service
        dispatch(new \\App\\Jobs\\NotificationJob([
            'type' => 'order',
            'customer_name' => $order->customer_name,
            'message' => 'Your order has been placed successfully.'
        ]))->onQueue('notification_queue');

        return response()->json($order->load('items'), 201);
    }

    public function storeReservation(Request $request)
    {
        $validated = $request->validate([
            'customer_name' => 'required|string',
            'table_number' => 'required|integer',
            'reservation_time' => 'required|date',
        ]);

        $res = Reservation::create($validated);

        dispatch(new \\App\\Jobs\\NotificationJob([
            'type' => 'reservation',
            'customer_name' => $res->customer_name,
            'message' => 'Table reserved successfully.'
        ]))->onQueue('notification_queue');

        return response()->json($res, 201);
    }
}
"""
create_file("order-service/app/Http/Controllers/OrderController.php", controller)

# Jobs (Dummy classes just to be serializable, wait actually we want to publish Raw messages, or make sure the namespace matches. 
# It's better to just use raw RabbitMQ publishing if namespaces don't match, or match the namespace to the receiver's job.)
job_order = """<?php
namespace App\\Jobs;
use Illuminate\\Bus\\Queueable;
use Illuminate\\Contracts\\Queue\\ShouldQueue;
use Illuminate\\Foundation\\Bus\\Dispatchable;
use Illuminate\\Queue\\InteractsWithQueue;
use Illuminate\\Queue\\SerializesModels;

class OrderStockJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;
    public $orderData;
    public function __construct($orderData) { $this->orderData = $orderData; }
    public function handle() {}
}
"""
create_file("order-service/app/Jobs/OrderStockJob.php", job_order)

job_notif = """<?php
namespace App\\Jobs;
use Illuminate\\Bus\\Queueable;
use Illuminate\\Contracts\\Queue\\ShouldQueue;
use Illuminate\\Foundation\\Bus\\Dispatchable;
use Illuminate\\Queue\\InteractsWithQueue;
use Illuminate\\Queue\\SerializesModels;

class NotificationJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;
    public $data;
    public function __construct($data) { $this->data = $data; }
    public function handle() {}
}
"""
create_file("order-service/app/Jobs/NotificationJob.php", job_notif)

# Routes
routes = """<?php
use Illuminate\\Support\\Facades\\Route;
use App\\Http\\Controllers\\OrderController;

Route::post('/orders', [OrderController::class, 'storeOrder']);
Route::post('/reservations', [OrderController::class, 'storeReservation']);
"""
create_file("order-service/routes/api.php", routes)

print("Order Service files generated.")
