import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)

# Migration
migration = """<?php
use Illuminate\\Database\\Migrations\\Migration;
use Illuminate\\Database\\Schema\\Blueprint;
use Illuminate\\Support\\Facades\\Schema;

return new class extends Migration
{
    public function up()
    {
        Schema::create('menus', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->text('description')->nullable();
            $table->decimal('price', 8, 2);
            $table->integer('stock')->default(0);
            $table->timestamps();
        });
    }

    public function down()
    {
        Schema::dropIfExists('menus');
    }
};
"""
# Assuming the file doesn't exist, we just create a new migration file.
# But it's easier to just write it to a fixed name that runs.
create_file("menu-service/database/migrations/2023_10_12_000000_create_menus_table.php", migration)

# Model
model = """<?php
namespace App\\Models;

use Illuminate\\Database\\Eloquent\\Factories\\HasFactory;
use Illuminate\\Database\\Eloquent\\Model;

class Menu extends Model
{
    use HasFactory;

    protected $fillable = ['name', 'description', 'price', 'stock'];
}
"""
create_file("menu-service/app/Models/Menu.php", model)

# Controller
controller = """<?php
namespace App\\Http\\Controllers;

use App\\Models\\Menu;
use Illuminate\\Http\\Request;

class MenuController extends Controller
{
    public function index()
    {
        return response()->json(Menu::all());
    }

    public function show($id)
    {
        $menu = Menu::find($id);
        if (!$menu) return response()->json(['message' => 'Not found'], 404);
        return response()->json($menu);
    }

    public function store(Request $request)
    {
        $validated = $request->validate([
            'name' => 'required|string|max:255',
            'description' => 'nullable|string',
            'price' => 'required|numeric',
            'stock' => 'required|integer',
        ]);

        $menu = Menu::create($validated);
        return response()->json($menu, 201);
    }
}
"""
create_file("menu-service/app/Http/Controllers/MenuController.php", controller)

# Routes
routes = """<?php
use Illuminate\\Support\\Facades\\Route;
use App\\Http\\Controllers\\MenuController;

Route::get('/menus', [MenuController::class, 'index']);
Route::get('/menus/{id}', [MenuController::class, 'show']);
Route::post('/menus', [MenuController::class, 'store']);
"""
create_file("menu-service/routes/api.php", routes)

# Queue Job
job = """<?php
namespace App\\Jobs;

use App\\Models\\Menu;
use Illuminate\\Bus\\Queueable;
use Illuminate\\Contracts\\Queue\\ShouldQueue;
use Illuminate\\Foundation\\Bus\\Dispatchable;
use Illuminate\\Queue\\InteractsWithQueue;
use Illuminate\\Queue\\SerializesModels;

class OrderStockJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    protected $orderData;

    public function __construct($orderData)
    {
        $this->orderData = $orderData;
        $this->onQueue('order_stock_queue');
    }

    public function handle()
    {
        // orderData is array of items, each has menu_id and quantity
        $items = $this->orderData['items'] ?? [];
        foreach ($items as $item) {
            $menu = Menu::find($item['menu_id']);
            if ($menu && $menu->stock >= $item['quantity']) {
                $menu->stock -= $item['quantity'];
                $menu->save();
            }
        }
    }
}
"""
create_file("menu-service/app/Jobs/OrderStockJob.php", job)

# Require package vladimir-yuldashev/laravel-queue-rabbitmq in menu-service via composer.json
# We will do this via another command.

print("Menu Service files generated.")
