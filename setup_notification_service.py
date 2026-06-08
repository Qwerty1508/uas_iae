import os

def create_file(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)

# Job
job_notif = """<?php
namespace App\\Jobs;
use Illuminate\\Bus\\Queueable;
use Illuminate\\Contracts\\Queue\\ShouldQueue;
use Illuminate\\Foundation\\Bus\\Dispatchable;
use Illuminate\\Queue\\InteractsWithQueue;
use Illuminate\\Queue\\SerializesModels;
use Illuminate\\Support\\Facades\\Log;

class NotificationJob implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;
    
    protected $data;
    
    public function __construct($data)
    {
        $this->data = $data;
        $this->onQueue('notification_queue');
    }

    public function handle()
    {
        // Simulate sending email/notification
        $type = $this->data['type'] ?? 'unknown';
        $customer = $this->data['customer_name'] ?? 'Guest';
        $msg = $this->data['message'] ?? '';
        
        Log::info("Sending Notification [{$type}] to {$customer}: {$msg}");
        // In a real system, you would integrate with an email provider (e.g. Mailgun/SendGrid)
    }
}
"""
create_file("notification-service/app/Jobs/NotificationJob.php", job_notif)

print("Notification Service files generated.")
