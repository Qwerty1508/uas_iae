<?php
namespace App\Jobs;

use App\Models\Menu;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;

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
